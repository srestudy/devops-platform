from django.db.models import Q
from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from common.exceptions import CustomAPIException
from .models import User, Role, Permission, Dept, IPWhitelist, OperationLog
from .serializers import (
    UserListSerializer, UserDetailSerializer, UserCreateSerializer, UserUpdateSerializer,
    UserProfileSerializer, PasswordChangeSerializer, RoleSerializer, PermissionSerializer,
    DeptSerializer, IPWhitelistSerializer, LoginSerializer, MenuTreeSerializer
)


def get_client_ip(request):
    """获取客户端真实IP"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class LoginView(TokenObtainPairView):
    """登录视图"""
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        try:
            user = User.objects.get(username=username, is_deleted=False)
        except User.DoesNotExist:
            raise CustomAPIException('用户名或密码错误', status_code=status.HTTP_401_UNAUTHORIZED)
        
        if not user.check_password(password):
            raise CustomAPIException('用户名或密码错误', status_code=status.HTTP_401_UNAUTHORIZED)
        
        if not user.is_active:
            raise CustomAPIException('账号已被禁用', status_code=status.HTTP_403_FORBIDDEN)
        
        # 更新登录信息
        ip = get_client_ip(request)
        user.last_login_ip = ip
        user.last_login_time = __import__('django.utils.timezone').utils.timezone.now()
        user.save(update_fields=['last_login_ip', 'last_login_time'])
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'code': 'success',
            'message': '登录成功',
            'data': {
                'access': str(refresh.access_token),
                'refresh': str(refresh),
                'expires': 3600,
            }
        })


class UserViewSet(viewsets.ModelViewSet):
    """用户管理视图集"""
    queryset = User.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['dept', 'is_staff', 'is_active', 'gender']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'retrieve':
            return UserDetailSerializer
        return UserListSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(
                Q(username__icontains=keyword) |
                Q(nickname__icontains=keyword) |
                Q(email__icontains=keyword) |
                Q(phone__icontains=keyword)
            )
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """获取当前用户信息"""
        serializer = UserProfileSerializer(request.user)
        data = serializer.data
        data['permission_codes'] = request.user.permission_codes
        return Response({'code': 'success', 'message': 'ok', 'data': data})
    
    @action(detail=False, methods=['put'])
    def change_password(self, request):
        """修改密码"""
        serializer = PasswordChangeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            raise CustomAPIException('原密码错误')
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'code': 'success', 'message': '密码修改成功', 'data': None})
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """退出登录"""
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception:
            pass
        return Response({'code': 'success', 'message': '退出成功', 'data': None})


class RoleViewSet(viewsets.ModelViewSet):
    """角色管理视图集"""
    queryset = Role.objects.filter(is_deleted=False)
    serializer_class = RoleSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(Q(name__icontains=keyword) | Q(code__icontains=keyword))
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class PermissionViewSet(viewsets.ModelViewSet):
    """权限管理视图集"""
    queryset = Permission.objects.filter(is_deleted=False)
    serializer_class = PermissionSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        type_filter = self.request.query_params.get('type')
        if type_filter:
            queryset = queryset.filter(type=type_filter)
        return queryset.order_by('sort')
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取权限树"""
        permissions = Permission.objects.filter(
            parent__isnull=True, is_deleted=False, status=True
        ).order_by('sort')
        serializer = PermissionSerializer(permissions, many=True)
        return Response({'code': 'success', 'message': 'ok', 'data': serializer.data})
    
    @action(detail=False, methods=['get'])
    def menu_tree(self, request):
        """获取当前用户的菜单树"""
        user = request.user
        if user.is_superuser:
            menus = Permission.objects.filter(
                type='menu', parent__isnull=True, is_deleted=False, status=True
            ).order_by('sort')
        else:
            codes = user.permission_codes
            # 获取用户有权限的所有菜单（包括子菜单）
            user_menus = Permission.objects.filter(
                type='menu', code__in=codes, is_deleted=False, status=True
            )
            # 获取这些菜单的顶级父菜单
            parent_ids = set()
            for menu in user_menus:
                if menu.parent:
                    parent_ids.add(menu.parent.id)
                    # 递归向上查找父菜单
                    current = menu.parent
                    while current.parent:
                        parent_ids.add(current.parent.id)
                        current = current.parent
            
            # 获取所有顶级父菜单（包括没有直接权限但有子菜单权限的父菜单）
            if parent_ids:
                menus = Permission.objects.filter(
                    type='menu', id__in=parent_ids, is_deleted=False, status=True
                ).order_by('sort')
            else:
                menus = Permission.objects.none()
        
        serializer = MenuTreeSerializer(menus, many=True)
        return Response({'code': 'success', 'message': 'ok', 'data': serializer.data})
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class DeptViewSet(viewsets.ModelViewSet):
    """部门管理视图集"""
    queryset = Dept.objects.filter(is_deleted=False)
    serializer_class = DeptSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(Q(name__icontains=keyword) | Q(code__icontains=keyword))
        return queryset.order_by('sort')
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取部门树"""
        depts = Dept.objects.filter(parent__isnull=True, is_deleted=False, status=True).order_by('sort')
        serializer = DeptSerializer(depts, many=True)
        return Response({'code': 'success', 'message': 'ok', 'data': serializer.data})
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class IPWhitelistViewSet(viewsets.ModelViewSet):
    """IP白名单管理视图集"""
    queryset = IPWhitelist.objects.filter(is_deleted=False)
    serializer_class = IPWhitelistSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['type', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(
                Q(ip__icontains=keyword) | Q(description__icontains=keyword)
            )
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class OperationLogViewSet(viewsets.ReadOnlyModelViewSet):
    """操作日志视图集"""
    queryset = OperationLog.objects.all()
    serializer_class = None
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['module', 'action', 'request_method', 'response_code']
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        
        keyword = request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(
                Q(request_path__icontains=keyword) |
                Q(user__username__icontains=keyword) |
                Q(ip__icontains=keyword)
            )
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            data = []
            for item in page:
                data.append({
                    'id': item.id,
                    'user': item.user.username if item.user else None,
                    'module': item.module,
                    'action': item.action,
                    'request_method': item.request_method,
                    'request_path': item.request_path,
                    'response_code': item.response_code,
                    'ip': item.ip,
                    'duration': item.duration,
                    'created_at': item.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                })
            return self.get_paginated_response(data)
        
        return Response({'code': 'success', 'message': 'ok', 'data': []})
