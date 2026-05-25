from rest_framework import serializers
from .models import Release


class ReleaseSerializer(serializers.ModelSerializer):
    app_name = serializers.CharField(source='app.name', read_only=True)
    env_name = serializers.CharField(source='env.name', read_only=True)
    approver_name = serializers.CharField(source='approver.nickname', read_only=True)
    
    class Meta:
        model = Release
        fields = '__all__'


class ReleaseListSerializer(serializers.ModelSerializer):
    app_name = serializers.CharField(source='app.name', read_only=True)
    env_name = serializers.CharField(source='env.name', read_only=True)
    approver_name = serializers.CharField(source='approver.nickname', read_only=True)
    
    class Meta:
        model = Release
        fields = ['id', 'title', 'app_name', 'env_name', 'version', 'deploy_type', 
                  'status', 'approver_name', 'approve_time', 'deploy_time', 'created_at']


class ReleaseApproveSerializer(serializers.Serializer):
    approved = serializers.BooleanField(required=True)
    comment = serializers.CharField(required=False, allow_blank=True)


class ReleaseDeploySerializer(serializers.Serializer):
    pass
