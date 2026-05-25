from django.db import models
from apps.system.models import BaseModel


class Job(BaseModel):
    """CI/CD Job"""
    JOB_TYPE_CHOICES = [
        ('build', '构建'),
        ('deploy', '部署'),
        ('test', '测试'),
    ]
    
    name = models.CharField(max_length=128, verbose_name='Job名称')
    code = models.CharField(max_length=128, unique=True, verbose_name='Job编码')
    job_type = models.CharField(max_length=32, choices=JOB_TYPE_CHOICES, default='build', verbose_name='类型')
    app = models.ForeignKey('cmdb.App', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='关联应用')
    jenkins_server = models.ForeignKey('jenkins.JenkinsServer', on_delete=models.CASCADE, verbose_name='Jenkins服务器')
    jenkins_job_name = models.CharField(max_length=256, verbose_name='Jenkins Job名')
    template = models.ForeignKey('repository.Template', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='关联模板')
    parameters = models.JSONField(default=dict, verbose_name='构建参数定义')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cicd_job'
        verbose_name = 'Job'
        verbose_name_plural = 'Job'
    
    def __str__(self):
        return self.name


class Build(BaseModel):
    """构建记录"""
    STATUS_CHOICES = [
        ('pending', '等待中'),
        ('running', '构建中'),
        ('success', '成功'),
        ('failure', '失败'),
        ('aborted', '已取消'),
    ]
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE, verbose_name='Job')
    build_number = models.IntegerField(verbose_name='构建号')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    params = models.JSONField(default=dict, verbose_name='构建参数')
    start_time = models.DateTimeField(null=True, blank=True, verbose_name='开始时间')
    end_time = models.DateTimeField(null=True, blank=True, verbose_name='结束时间')
    duration = models.FloatField(default=0, verbose_name='耗时(秒)')
    triggered_by = models.ForeignKey('system.User', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='触发人')
    console_output = models.TextField(blank=True, verbose_name='构建日志')
    
    class Meta:
        db_table = 'cicd_build'
        verbose_name = '构建记录'
        verbose_name_plural = '构建记录'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.job.name} #{self.build_number}"
