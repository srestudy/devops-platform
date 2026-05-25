from django.db import models
from apps.system.models import BaseModel


class JenkinsServer(BaseModel):
    """Jenkins 服务器配置"""
    name = models.CharField(max_length=64, verbose_name='名称')
    url = models.URLField(verbose_name='Jenkins地址')
    username = models.CharField(max_length=64, verbose_name='用户名')
    token = models.CharField(max_length=256, verbose_name='API Token')
    description = models.TextField(blank=True, verbose_name='描述')
    is_active = models.BooleanField(default=True, verbose_name='启用')
    
    class Meta:
        db_table = 'jenkins_server'
        verbose_name = 'Jenkins服务器'
        verbose_name_plural = 'Jenkins服务器'
    
    def __str__(self):
        return self.name


class JenkinsJob(models.Model):
    """Jenkins Job"""
    server = models.ForeignKey(JenkinsServer, on_delete=models.CASCADE, related_name='jobs', verbose_name='所属服务器')
    remote_name = models.CharField(max_length=256, verbose_name='远程名称')
    name = models.CharField(max_length=256, verbose_name='名称')
    url = models.URLField(blank=True, verbose_name='Job URL')
    is_enabled = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        db_table = 'jenkins_job'
        verbose_name = 'Jenkins Job'
        verbose_name_plural = 'Jenkins Jobs'
        unique_together = ['server', 'remote_name']
    
    def __str__(self):
        return f"{self.server.name}/{self.name}"
