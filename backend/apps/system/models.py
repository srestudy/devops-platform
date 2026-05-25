from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
import uuid


class BaseModel(models.Model):
    """基础模型"""
    id = models.BigAutoField(primary_key=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    is_deleted = models.BooleanField(default=False, verbose_name='是否删除')
    
    class Meta:
        abstract = True
        ordering = ['-created_at']


class Dept(BaseModel):
    """部门"""
    name = models.CharField(max_length=64, verbose_name='部门名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='部门编码')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, verbose_name='上级部门')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'system_dept'
        verbose_name = '部门'
        verbose_name_plural = '部门'
    
    def __str__(self):
        return self.name


class Permission(BaseModel):
    """权限"""
    PERM_TYPE_CHOICES = [
        ('menu', '菜单'),
        ('button', '按钮'),
        ('api', '接口'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='权限名称')
    code = models.CharField(max_length=128, unique=True, verbose_name='权限标识')
    type = models.CharField(max_length=16, choices=PERM_TYPE_CHOICES, default='menu', verbose_name='权限类型')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, verbose_name='上级权限')
    path = models.CharField(max_length=256, blank=True, verbose_name='路由路径')
    component = models.CharField(max_length=256, blank=True, verbose_name='组件路径')
    icon = models.CharField(max_length=64, blank=True, verbose_name='图标')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'system_permission'
        verbose_name = '权限'
        verbose_name_plural = '权限'
    
    def __str__(self):
        return self.name


class Role(BaseModel):
    """角色"""
    name = models.CharField(max_length=64, verbose_name='角色名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='角色编码')
    permissions = models.ManyToManyField(Permission, blank=True, verbose_name='权限')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    description = models.TextField(blank=True, verbose_name='描述')
    
    class Meta:
        db_table = 'system_role'
        verbose_name = '角色'
        verbose_name_plural = '角色'
    
    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin, BaseModel):
    """用户"""
    GENDER_CHOICES = [
        ('male', '男'),
        ('female', '女'),
        ('unknown', '未知'),
    ]
    
    username = models.CharField(max_length=64, unique=True, verbose_name='用户名')
    nickname = models.CharField(max_length=64, blank=True, verbose_name='昵称')
    email = models.EmailField(blank=True, verbose_name='邮箱')
    phone = models.CharField(max_length=20, blank=True, verbose_name='手机号')
    avatar = models.URLField(blank=True, verbose_name='头像')
    gender = models.CharField(max_length=16, choices=GENDER_CHOICES, default='unknown', verbose_name='性别')
    dept = models.ForeignKey(Dept, null=True, blank=True, on_delete=models.SET_NULL, verbose_name='部门')
    roles = models.ManyToManyField(Role, blank=True, verbose_name='角色')
    is_staff = models.BooleanField(default=False, verbose_name='管理员')
    is_active = models.BooleanField(default=True, verbose_name='激活状态')
    last_login_ip = models.GenericIPAddressField(blank=True, null=True, verbose_name='最后登录IP')
    last_login_time = models.DateTimeField(blank=True, null=True, verbose_name='最后登录时间')
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']
    
    class Meta:
        db_table = 'system_user'
        verbose_name = '用户'
        verbose_name_plural = '用户'
    
    def __str__(self):
        return self.username
    
    @property
    def permission_codes(self):
        """获取用户所有权限标识"""
        codes = set()
        for role in self.roles.filter(status=True, is_deleted=False):
            for perm in role.permissions.filter(status=True, is_deleted=False):
                codes.add(perm.code)
        return list(codes)


class OperationLog(BaseModel):
    """操作日志"""
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, verbose_name='操作用户')
    module = models.CharField(max_length=64, verbose_name='操作模块')
    action = models.CharField(max_length=64, verbose_name='操作类型')
    description = models.TextField(blank=True, verbose_name='操作描述')
    request_method = models.CharField(max_length=16, verbose_name='请求方法')
    request_path = models.CharField(max_length=512, verbose_name='请求路径')
    request_body = models.TextField(blank=True, verbose_name='请求参数')
    response_code = models.IntegerField(verbose_name='响应状态码')
    ip = models.GenericIPAddressField(verbose_name='IP地址')
    user_agent = models.TextField(blank=True, verbose_name='User-Agent')
    duration = models.FloatField(default=0, verbose_name='耗时(秒)')
    
    class Meta:
        db_table = 'system_operation_log'
        verbose_name = '操作日志'
        verbose_name_plural = '操作日志'
    
    def __str__(self):
        return f"{self.user} {self.action} {self.module}"


class IPWhitelist(BaseModel):
    """IP白名单"""
    TYPE_CHOICES = [
        ('global', '全局'),
        ('user', '指定用户'),
    ]
    
    ip = models.GenericIPAddressField(verbose_name='IP地址')
    type = models.CharField(max_length=16, choices=TYPE_CHOICES, default='global', verbose_name='类型')
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE, verbose_name='用户')
    description = models.CharField(max_length=256, blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'system_ip_whitelist'
        verbose_name = 'IP白名单'
        verbose_name_plural = 'IP白名单'
        unique_together = ['ip', 'type', 'user']
    
    def __str__(self):
        return self.ip
