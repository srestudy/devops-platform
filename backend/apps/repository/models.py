from django.db import models
from apps.system.models import BaseModel


class Template(BaseModel):
    """代码/配置模板"""
    TEMPLATE_TYPE_CHOICES = [
        ('jenkinsfile', 'Jenkinsfile'),
        ('dockerfile', 'Dockerfile'),
        ('k8s_yaml', 'K8s YAML'),
        ('shell', 'Shell脚本'),
        ('sql', 'SQL脚本'),
        ('config', '配置文件'),
    ]
    
    name = models.CharField(max_length=128, verbose_name='模板名称')
    code = models.CharField(max_length=128, unique=True, verbose_name='模板编码')
    type = models.CharField(max_length=32, choices=TEMPLATE_TYPE_CHOICES, verbose_name='类型')
    content = models.TextField(verbose_name='模板内容')
    variables = models.JSONField(default=dict, verbose_name='变量定义')
    description = models.TextField(blank=True, verbose_name='描述')
    version = models.CharField(max_length=32, default='1.0.0', verbose_name='版本')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'repo_template'
        verbose_name = '模板'
        verbose_name_plural = '模板'
    
    def __str__(self):
        return self.name


class Script(BaseModel):
    """脚本库"""
    SCRIPT_TYPE_CHOICES = [
        ('shell', 'Shell'),
        ('python', 'Python'),
        ('sql', 'SQL'),
        ('groovy', 'Groovy'),
    ]
    
    name = models.CharField(max_length=128, verbose_name='脚本名称')
    code = models.CharField(max_length=128, unique=True, verbose_name='脚本编码')
    type = models.CharField(max_length=32, choices=SCRIPT_TYPE_CHOICES, verbose_name='类型')
    content = models.TextField(verbose_name='脚本内容')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'repo_script'
        verbose_name = '脚本'
        verbose_name_plural = '脚本'
    
    def __str__(self):
        return self.name
