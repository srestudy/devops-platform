from django.db import models
from apps.system.models import BaseModel


class SonarProject(BaseModel):
    """SonarQube 项目"""
    name = models.CharField(max_length=128, verbose_name='项目名称')
    key = models.CharField(max_length=128, unique=True, verbose_name='项目Key')
    app = models.ForeignKey('cmdb.App', on_delete=models.CASCADE, verbose_name='关联应用')
    sonar_url = models.URLField(verbose_name='Sonar地址')
    sonar_token = models.CharField(max_length=256, verbose_name='Sonar Token')
    description = models.TextField(blank=True, verbose_name='描述')
    status = models.BooleanField(default=True, verbose_name='状态')
    
    class Meta:
        db_table = 'quality_sonar_project'
        verbose_name = 'Sonar项目'
        verbose_name_plural = 'Sonar项目'
    
    def __str__(self):
        return self.name


class QualityReport(BaseModel):
    """代码质量报告"""
    project = models.ForeignKey(SonarProject, on_delete=models.CASCADE, verbose_name='项目')
    version = models.CharField(max_length=64, verbose_name='版本')
    bugs = models.IntegerField(default=0, verbose_name='Bugs')
    vulnerabilities = models.IntegerField(default=0, verbose_name='漏洞')
    code_smells = models.IntegerField(default=0, verbose_name='坏味道')
    coverage = models.FloatField(default=0, verbose_name='覆盖率(%)')
    duplicated_lines_density = models.FloatField(default=0, verbose_name='重复率(%)')
    lines_of_code = models.IntegerField(default=0, verbose_name='代码行数')
    report_url = models.URLField(blank=True, verbose_name='报告链接')
    raw_data = models.JSONField(default=dict, verbose_name='原始数据')
    
    class Meta:
        db_table = 'quality_report'
        verbose_name = '质量报告'
        verbose_name_plural = '质量报告'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.project.name} - {self.version}"
