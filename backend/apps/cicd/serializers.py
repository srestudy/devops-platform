from rest_framework import serializers
from .models import Job, Build


class JobSerializer(serializers.ModelSerializer):
    """Job序列化器"""
    app_name = serializers.CharField(source='app.name', read_only=True)
    jenkins_server_name = serializers.CharField(source='jenkins_server.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    class Meta:
        model = Job
        fields = '__all__'


class JobListSerializer(serializers.ModelSerializer):
    """Job列表序列化器"""
    app = serializers.IntegerField(source='app.id', read_only=True, allow_null=True)
    app_name = serializers.CharField(source='app.name', read_only=True)
    jenkins_server = serializers.IntegerField(source='jenkins_server.id', read_only=True, allow_null=True)
    jenkins_server_name = serializers.CharField(source='jenkins_server.name', read_only=True)
    template = serializers.IntegerField(source='template.id', read_only=True, allow_null=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    class Meta:
        model = Job
        fields = ['id', 'name', 'code', 'job_type', 'app', 'app_name', 'jenkins_server', 
                  'jenkins_server_name', 'jenkins_job_name', 'template', 'template_name',
                  'parameters', 'description', 'status', 'created_at']


class BuildSerializer(serializers.ModelSerializer):
    """构建记录序列化器"""
    job_name = serializers.CharField(source='job.name', read_only=True)
    triggered_by_name = serializers.CharField(source='triggered_by.nickname', read_only=True)
    
    class Meta:
        model = Build
        fields = ['id', 'job', 'job_name', 'build_number', 'status', 'params', 'start_time', 
                  'end_time', 'duration', 'triggered_by', 'triggered_by_name', 'console_output',
                  'created_at']


class BuildTriggerSerializer(serializers.Serializer):
    """触发构建序列化器"""
    params = serializers.DictField(required=False, default=dict)


class BuildLogSerializer(serializers.Serializer):
    """构建日志序列化器"""
    offset = serializers.IntegerField(required=False, default=0)
