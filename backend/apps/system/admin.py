from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Role, Permission, Dept, OperationLog, IPWhitelist


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username', 'nickname', 'email', 'phone', 'dept', 'is_staff', 'is_active', 'created_at']
    list_filter = ['is_staff', 'is_active', 'gender', 'dept']
    search_fields = ['username', 'nickname', 'email', 'phone']
    fieldsets = [
        (None, {'fields': ['username', 'password']}),
        ('个人信息', {'fields': ['nickname', 'email', 'phone', 'avatar', 'gender', 'dept']}),
        ('权限', {'fields': ['is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions', 'roles']}),
        ('登录信息', {'fields': ['last_login_ip', 'last_login_time']}),
    ]
    add_fieldsets = [
        (None, {
            'classes': ['wide'],
            'fields': ['username', 'password1', 'password2'],
        }),
    ]


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'status', 'sort', 'created_at']
    list_filter = ['status']
    search_fields = ['name', 'code']
    filter_horizontal = ['permissions']


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'type', 'path', 'sort', 'status']
    list_filter = ['type', 'status']
    search_fields = ['name', 'code']


@admin.register(Dept)
class DeptAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'parent', 'sort', 'status']
    list_filter = ['status']
    search_fields = ['name', 'code']


@admin.register(OperationLog)
class OperationLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'action', 'request_method', 'request_path', 'response_code', 'ip', 'duration', 'created_at']
    list_filter = ['module', 'action', 'request_method', 'response_code']
    search_fields = ['user__username', 'request_path', 'ip']
    readonly_fields = [f.name for f in OperationLog._meta.fields]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(IPWhitelist)
class IPWhitelistAdmin(admin.ModelAdmin):
    list_display = ['ip', 'type', 'user', 'status', 'description']
    list_filter = ['type', 'status']
    search_fields = ['ip', 'description']
