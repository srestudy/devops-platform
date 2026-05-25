from rest_framework import serializers
from .models import JenkinsServer, JenkinsJob


class JenkinsServerSerializer(serializers.ModelSerializer):
    """Jenkins 服务器序列化器"""
    api_token = serializers.CharField(write_only=True, required=False, allow_blank=True)
    
    class Meta:
        model = JenkinsServer
        fields = ['id', 'name', 'url', 'username', 'token', 'api_token', 'description', 'is_active', 'created_at']
        read_only_fields = ['created_at']
    
    def create(self, validated_data):
        api_token = validated_data.pop('api_token', None)
        if api_token:
            validated_data['token'] = api_token
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        api_token = validated_data.pop('api_token', None)
        if api_token:
            instance.token = api_token
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class JenkinsServerListSerializer(serializers.ModelSerializer):
    """Jenkins 服务器列表序列化器"""
    
    class Meta:
        model = JenkinsServer
        fields = ['id', 'name', 'url', 'username', 'description', 'is_active', 'created_at']


class JenkinsJobSerializer(serializers.ModelSerializer):
    """Jenkins Job 序列化器"""
    server_name = serializers.CharField(source='server.name', read_only=True)
    
    class Meta:
        model = JenkinsJob
        fields = ['id', 'server', 'server_name', 'remote_name', 'name', 'url', 'is_enabled', 'created_at', 'updated_at']
