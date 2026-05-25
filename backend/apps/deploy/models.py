from django.db import models
from apps.system.models import BaseModel


class Release(BaseModel):
    """发布单"""
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('pending', '待审批'),
        ('approved', '已审批'),
        ('rejected', '已拒绝'),
        ('deploying', '发布中'),
        ('success', '发布成功'),
        ('failure', '发布失败'),
        ('rolled_back', '已回滚'),
    ]
    
    DEPLOY_TYPE_CHOICES = [
        ('full', '全量发布'),
        ('rolling', '滚动发布'),
        ('blue_green', '蓝绿发布'),
        ('canary', '灰度发布'),
    ]
    
    title = models.CharField(max_length=256, verbose_name='发布标题')
    app = models.ForeignKey('cmdb.App', on_delete=models.CASCADE, verbose_name='应用')
    env = models.ForeignKey('cmdb.Environment', on_delete=models.CASCADE, verbose_name='环境')
    version = models.CharField(max_length=128, verbose_name='版本号')
    git_tag = models.CharField(max_length=128, blank=True, verbose_name='Git标签')
    git_commit = models.CharField(max_length=64, blank=True, verbose_name='Git Commit')
    deploy_type = models.CharField(max_length=32, choices=DEPLOY_TYPE_CHOICES, default='full', verbose_name='发布类型')
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='draft', verbose_name='状态')
    description = models.TextField(blank=True, verbose_name='发布说明')
    approver = models.ForeignKey('system.User', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='审批人')
    approve_time = models.DateTimeField(null=True, blank=True, verbose_name='审批时间')
    approve_comment = models.TextField(blank=True, verbose_name='审批意见')
    deploy_time = models.DateTimeField(null=True, blank=True, verbose_name='发布时间')
    deploy_log = models.TextField(blank=True, verbose_name='发布日志')
    build = models.ForeignKey('cicd.Build', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='关联构建')
    prev_version = models.CharField(max_length=128, blank=True, verbose_name='上一版本')
    
    class Meta:
        db_table = 'deploy_release'
        verbose_name = '发布单'
        verbose_name_plural = '发布单'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
