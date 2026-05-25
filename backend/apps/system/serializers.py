from rest_framework import serializers
from django.contrib.auth.hashers import make_password
from .models import User, Role, Permission, Dept, IPWhitelist


class DeptSerializer(serializers.ModelSerializer):
    """部门序列化器"""
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Dept
        fields = ['id', 'name', 'code', 'parent', 'parent_name', 'sort', 'status', 'created_at', 'updated_at']


class PermissionSerializer(serializers.ModelSerializer):
    """权限序列化器"""
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = Permission
        fields = ['id', 'name', 'code', 'type', 'parent', 'parent_name', 'path', 
                  'component', 'icon', 'sort', 'status', 'children', 'created_at']
    
    def get_children(self, obj):
        if hasattr(obj, '_cached_children'):
            children = obj._cached_children
        else:
            children = Permission.objects.filter(parent=obj, is_deleted=False, status=True).order_by('sort')
        return PermissionSerializer(children, many=True).data


class RoleSerializer(serializers.ModelSerializer):
    """角色序列化器"""
    permissions = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Permission.objects.filter(is_deleted=False), required=False
    )
    permission_names = serializers.SerializerMethodField()
    
    class Meta:
        model = Role
        fields = ['id', 'name', 'code', 'permissions', 'permission_names', 'sort', 'status', 
                  'description', 'created_at', 'updated_at']
    
    def get_permission_names(self, obj):
        return [p.name for p in obj.permissions.filter(status=True)]


class UserListSerializer(serializers.ModelSerializer):
    """用户列表序列化器"""
    dept_name = serializers.CharField(source='dept.name', read_only=True)
    role_names = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'email', 'phone', 'avatar', 'gender',
                  'dept', 'dept_name', 'role_names', 'is_staff', 'is_active', 
                  'last_login_ip', 'last_login_time', 'created_at']
    
    def get_role_names(self, obj):
        return [r.name for r in obj.roles.filter(status=True)]


class UserDetailSerializer(serializers.ModelSerializer):
    """用户详情序列化器"""
    dept_name = serializers.CharField(source='dept.name', read_only=True)
    roles = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Role.objects.filter(is_deleted=False), required=False
    )
    role_names = serializers.SerializerMethodField()
    permission_codes = serializers.ListField(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'email', 'phone', 'avatar', 'gender',
                  'dept', 'dept_name', 'roles', 'role_names', 'permission_codes',
                  'is_staff', 'is_active', 'last_login_ip', 'last_login_time', 'created_at']
    
    def get_role_names(self, obj):
        return [r.name for r in obj.roles.filter(status=True)]


class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器"""
    roles = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Role.objects.filter(is_deleted=False), required=False
    )
    password = serializers.CharField(write_only=True, min_length=6)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'email', 'phone', 'avatar', 'gender',
                  'dept', 'roles', 'password', 'is_staff', 'is_active']
    
    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data['password'])
        roles = validated_data.pop('roles', [])
        user = User.objects.create(**validated_data)
        user.roles.set(roles)
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """用户更新序列化器"""
    roles = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Role.objects.filter(is_deleted=False), required=False
    )
    password = serializers.CharField(write_only=True, min_length=6, required=False)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'email', 'phone', 'avatar', 'gender',
                  'dept', 'roles', 'password', 'is_staff', 'is_active']
    
    def update(self, instance, validated_data):
        roles = validated_data.pop('roles', None)
        password = validated_data.pop('password', None)
        
        if password:
            instance.set_password(password)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if roles is not None:
            instance.roles.set(roles)
        
        return instance


class UserProfileSerializer(serializers.ModelSerializer):
    """用户个人信息序列化器"""
    dept_name = serializers.CharField(source='dept.name', read_only=True)
    role_names = serializers.SerializerMethodField()
    permission_codes = serializers.ListField(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'nickname', 'email', 'phone', 'avatar', 'gender',
                  'dept', 'dept_name', 'role_names', 'permission_codes', 'created_at']
    
    def get_role_names(self, obj):
        return [r.name for r in obj.roles.filter(status=True)]


class PasswordChangeSerializer(serializers.Serializer):
    """修改密码序列化器"""
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, min_length=6, write_only=True)


class IPWhitelistSerializer(serializers.ModelSerializer):
    """IP白名单序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = IPWhitelist
        fields = ['id', 'ip', 'type', 'user', 'username', 'description', 'status', 'created_at']


class LoginSerializer(serializers.Serializer):
    """登录序列化器"""
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)


class MenuTreeSerializer(serializers.ModelSerializer):
    """菜单树序列化器"""
    children = serializers.SerializerMethodField()
    meta = serializers.SerializerMethodField()
    
    class Meta:
        model = Permission
        fields = ['id', 'name', 'path', 'component', 'icon', 'sort', 'children', 'meta']
    
    def get_children(self, obj):
        if obj.type != 'menu':
            return []
        children = Permission.objects.filter(
            parent=obj, type='menu', is_deleted=False, status=True
        ).order_by('sort')
        return MenuTreeSerializer(children, many=True).data
    
    def get_meta(self, obj):
        return {
            'title': obj.name,
            'icon': obj.icon or 'Menu',
            'hidden': False,
        }
