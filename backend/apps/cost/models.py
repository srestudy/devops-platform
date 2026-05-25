from django.db import models
from apps.system.models import BaseModel


class CloudAccount(BaseModel):
    """云账号"""
    PROVIDER_CHOICES = [
        ('aliyun', '阿里云'),
        ('tencent', '腾讯云'),
        ('aws', 'AWS'),
        ('huawei', '华为云'),
    ]
    
    name = models.CharField(max_length=64, verbose_name='名称')
    provider = models.CharField(max_length=32, choices=PROVIDER_CHOICES, verbose_name='云厂商')
    account_id = models.CharField(max_length=128, verbose_name='账号ID')
    access_key = models.CharField(max_length=256, verbose_name='AccessKey')
    secret_key = models.CharField(max_length=256, verbose_name='SecretKey')
    region = models.CharField(max_length=64, default='cn-hangzhou', verbose_name='默认区域')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cost_cloud_account'
        verbose_name = '云账号'
        verbose_name_plural = '云账号'
    
    def __str__(self):
        return self.name


class CloudResource(BaseModel):
    """云资源"""
    RESOURCE_TYPE_CHOICES = [
        ('ecs', 'ECS'),
        ('rds', 'RDS'),
        ('slb', 'SLB'),
        ('oss', 'OSS'),
        ('redis', 'Redis'),
        ('kafka', 'Kafka'),
        ('k8s', 'K8s'),
        ('other', '其他'),
    ]
    
    account = models.ForeignKey(CloudAccount, on_delete=models.CASCADE, verbose_name='云账号')
    resource_id = models.CharField(max_length=256, verbose_name='资源ID')
    resource_name = models.CharField(max_length=256, verbose_name='资源名称')
    resource_type = models.CharField(max_length=32, choices=RESOURCE_TYPE_CHOICES, verbose_name='资源类型')
    region = models.CharField(max_length=64, verbose_name='区域')
    zone = models.CharField(max_length=64, blank=True, verbose_name='可用区')
    specs = models.JSONField(default=dict, verbose_name='规格配置')
    tags = models.JSONField(default=dict, verbose_name='标签')
    status = models.CharField(max_length=32, default='running', verbose_name='资源状态')
    monthly_cost = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='月费用')
    app = models.ForeignKey('cmdb.App', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='归属应用')
    env = models.ForeignKey('cmdb.Environment', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='归属环境')
    
    class Meta:
        db_table = 'cost_cloud_resource'
        verbose_name = '云资源'
        verbose_name_plural = '云资源'
        unique_together = ['account', 'resource_id']
    
    def __str__(self):
        return self.resource_name


class CostBill(BaseModel):
    """账单记录"""
    account = models.ForeignKey(CloudAccount, on_delete=models.CASCADE, verbose_name='云账号')
    resource = models.ForeignKey(CloudResource, null=True, blank=True, on_delete=models.SET_NULL, verbose_name='关联资源')
    bill_date = models.DateField(verbose_name='账单日期')
    product_name = models.CharField(max_length=128, verbose_name='产品名称')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='金额')
    currency = models.CharField(max_length=16, default='CNY', verbose_name='货币')
    app = models.ForeignKey('cmdb.App', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='归属应用')
    env = models.ForeignKey('cmdb.Environment', null=True, blank=True, on_delete=models.SET_NULL, verbose_name='归属环境')
    raw_data = models.JSONField(default=dict, verbose_name='原始数据')
    
    class Meta:
        db_table = 'cost_bill'
        verbose_name = '账单'
        verbose_name_plural = '账单'
        ordering = ['-bill_date']
    
    def __str__(self):
        return f"{self.account.name} - {self.bill_date} - {self.amount}"


class Budget(BaseModel):
    """预算预警"""
    PERIOD_CHOICES = [
        ('monthly', '月度'),
        ('quarterly', '季度'),
        ('yearly', '年度'),
    ]
    
    name = models.CharField(max_length=128, verbose_name='预算名称')
    period = models.CharField(max_length=32, choices=PERIOD_CHOICES, default='monthly', verbose_name='周期')
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='预算金额')
    alert_threshold = models.IntegerField(default=80, verbose_name='预警阈值(%)')
    alert_channels = models.ManyToManyField('alert.AlertChannel', blank=True, verbose_name='告警渠道')
    apps = models.ManyToManyField('cmdb.App', blank=True, verbose_name='关联应用')
    envs = models.ManyToManyField('cmdb.Environment', blank=True, verbose_name='关联环境')
    accounts = models.ManyToManyField(CloudAccount, blank=True, verbose_name='关联云账号')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'cost_budget'
        verbose_name = '预算'
        verbose_name_plural = '预算'
    
    def __str__(self):
        return self.name
