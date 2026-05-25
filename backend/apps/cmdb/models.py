from django.db import models
from apps.system.models import BaseModel


class BusinessLine(BaseModel):
    """业务线"""
    name = models.CharField(max_length=64, verbose_name='名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='编码')
    description = models.TextField(blank=True, verbose_name='描述')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cmdb_business_line'
        verbose_name = '业务线'
        verbose_name_plural = '业务线'
    
    def __str__(self):
        return self.name


class Product(BaseModel):
    """产品"""
    name = models.CharField(max_length=64, verbose_name='名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='编码')
    business_line = models.ForeignKey(BusinessLine, on_delete=models.CASCADE, verbose_name='业务线')
    description = models.TextField(blank=True, verbose_name='描述')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cmdb_product'
        verbose_name = '产品'
        verbose_name_plural = '产品'
    
    def __str__(self):
        return self.name


class Environment(BaseModel):
    """环境"""
    ENV_TYPE_CHOICES = [
        ('dev', '开发'),
        ('test', '测试'),
        ('staging', '预发'),
        ('prod', '生产'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='编码')
    env_type = models.CharField(max_length=32, choices=ENV_TYPE_CHOICES, verbose_name='环境类型')
    description = models.TextField(blank=True, verbose_name='描述')
    sort = models.IntegerField(default=0, verbose_name='排序')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cmdb_environment'
        verbose_name = '环境'
        verbose_name_plural = '环境'
    
    def __str__(self):
        return self.name


class App(BaseModel):
    """应用"""
    APP_TYPE_CHOICES = [
        ('java', 'Java'),
        ('go', 'Go'),
        ('node', 'Node.js'),
        ('python', 'Python'),
        ('php', 'PHP'),
        ('other', '其他'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='名称')
    code = models.CharField(max_length=64, unique=True, verbose_name='编码')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='产品')
    app_type = models.CharField(max_length=32, choices=APP_TYPE_CHOICES, default='java', verbose_name='类型')
    git_url = models.URLField(blank=True, verbose_name='Git地址')
    environments = models.ManyToManyField(Environment, blank=True, related_name='apps', verbose_name='关联环境')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cmdb_app'
        verbose_name = '应用'
        verbose_name_plural = '应用'
    
    def __str__(self):
        return self.name


class Host(BaseModel):
    """主机"""
    OS_TYPE_CHOICES = [
        ('linux', 'Linux'),
        ('windows', 'Windows'),
        ('macos', 'macOS'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='名称')
    ip = models.GenericIPAddressField(verbose_name='IP地址')
    port = models.IntegerField(default=22, verbose_name='端口')
    os_type = models.CharField(max_length=32, choices=OS_TYPE_CHOICES, default='linux', verbose_name='操作系统')
    environment = models.ForeignKey(Environment, on_delete=models.SET_NULL, null=True, blank=True, related_name='hosts', verbose_name='所属环境')
    cpu = models.CharField(max_length=64, blank=True, verbose_name='CPU')
    memory = models.CharField(max_length=64, blank=True, verbose_name='内存')
    disk = models.CharField(max_length=64, blank=True, verbose_name='磁盘')
    tags = models.JSONField(default=list, verbose_name='标签')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cmdb_host'
        verbose_name = '主机'
        verbose_name_plural = '主机'
    
    def __str__(self):
        return f"{self.name}({self.ip})"


class AppConfig(BaseModel):
    """应用配置变量"""
    CONFIG_TYPE_CHOICES = [
        ('env', '环境变量'),
        ('file', '配置文件'),
        ('secret', '密钥'),
        ('property', '属性'),
    ]
    
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name='configs', verbose_name='应用')
    env = models.ForeignKey(Environment, on_delete=models.CASCADE, null=True, blank=True, related_name='configs', verbose_name='环境')
    config_type = models.CharField(max_length=20, choices=CONFIG_TYPE_CHOICES, default='env', verbose_name='配置类型')
    key = models.CharField(max_length=256, verbose_name='键')
    value = models.TextField(verbose_name='值')
    description = models.TextField(blank=True, verbose_name='描述')
    is_sensitive = models.BooleanField(default=False, verbose_name='是否敏感')
    sort = models.IntegerField(default=0, verbose_name='排序')
    
    class Meta:
        db_table = 'cmdb_app_config'
        verbose_name = '应用配置'
        verbose_name_plural = '应用配置'
        unique_together = ['app', 'env', 'key']
        ordering = ['sort', 'id']
    
    def __str__(self):
        return f"{self.app.name} - {self.key}"


class AppDependency(BaseModel):
    """应用依赖关系"""
    DEP_TYPE_CHOICES = [
        ('api', 'API调用'),
        ('db', '数据库'),
        ('cache', '缓存'),
        ('mq', '消息队列'),
        ('rpc', 'RPC调用'),
        ('other', '其他'),
    ]
    
    source_app = models.ForeignKey(App, on_delete=models.CASCADE, related_name='dependencies', verbose_name='源应用')
    target_app = models.ForeignKey(App, on_delete=models.CASCADE, related_name='dependents', verbose_name='目标应用')
    dep_type = models.CharField(max_length=20, choices=DEP_TYPE_CHOICES, default='api', verbose_name='依赖类型')
    description = models.TextField(blank=True, verbose_name='描述')
    
    class Meta:
        db_table = 'cmdb_app_dependency'
        verbose_name = '应用依赖'
        verbose_name_plural = '应用依赖'
        unique_together = ['source_app', 'target_app']
    
    def __str__(self):
        return f"{self.source_app.name} -> {self.target_app.name}"


class AppHostMapping(BaseModel):
    """应用-主机关联"""
    app = models.ForeignKey(App, on_delete=models.CASCADE, verbose_name='应用')
    env = models.ForeignKey(Environment, on_delete=models.CASCADE, verbose_name='环境')
    host = models.ForeignKey(Host, on_delete=models.CASCADE, verbose_name='主机')
    deploy_path = models.CharField(max_length=512, blank=True, verbose_name='部署路径')
    
    class Meta:
        db_table = 'cmdb_app_host_mapping'
        verbose_name = '应用主机关联'
        verbose_name_plural = '应用主机关联'
        unique_together = ['app', 'env', 'host']
    
    def __str__(self):
        return f"{self.app.name} - {self.env.name} - {self.host.name}"
