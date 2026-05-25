from django.db import models
from apps.system.models import BaseModel


class AlertChannel(BaseModel):
    """告警渠道"""
    CHANNEL_TYPE_CHOICES = [
        ('webhook', 'Webhook'),
        ('dingtalk', '钉钉'),
        ('wechat', '企业微信'),
        ('lark', '飞书'),
        ('email', '邮件'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='名称')
    channel_type = models.CharField(max_length=32, choices=CHANNEL_TYPE_CHOICES, verbose_name='类型')
    config = models.JSONField(default=dict, verbose_name='配置')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'alert_channel'
        verbose_name = '告警渠道'
        verbose_name_plural = '告警渠道'
    
    def __str__(self):
        return self.name


class AlertRule(BaseModel):
    """告警规则"""
    RULE_TYPE_CHOICES = [
        ('build_fail', '构建失败'),
        ('deploy_fail', '发布失败'),
        ('jenkins_offline', 'Jenkins离线'),
        ('custom', '自定义'),
    ]
    
    name = models.CharField(max_length=128, verbose_name='规则名称')
    rule_type = models.CharField(max_length=32, choices=RULE_TYPE_CHOICES, verbose_name='规则类型')
    channels = models.ManyToManyField(AlertChannel, verbose_name='告警渠道')
    condition = models.JSONField(default=dict, verbose_name='触发条件')
    cooldown = models.IntegerField(default=300, verbose_name='冷却时间(秒)')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'alert_rule'
        verbose_name = '告警规则'
        verbose_name_plural = '告警规则'
    
    def __str__(self):
        return self.name


class AlertHistory(BaseModel):
    """告警历史"""
    STATUS_CHOICES = [
        ('pending', '待发送'),
        ('sent', '已发送'),
        ('failed', '发送失败'),
    ]
    
    rule = models.ForeignKey(AlertRule, on_delete=models.CASCADE, verbose_name='规则')
    channel = models.ForeignKey(AlertChannel, on_delete=models.CASCADE, verbose_name='渠道')
    title = models.CharField(max_length=256, verbose_name='标题')
    content = models.TextField(verbose_name='内容')
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default='pending', verbose_name='状态')
    error_msg = models.TextField(blank=True, verbose_name='错误信息')
    
    class Meta:
        db_table = 'alert_history'
        verbose_name = '告警历史'
        verbose_name_plural = '告警历史'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
