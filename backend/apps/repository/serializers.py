from rest_framework import serializers
from .models import Template, Script


class TemplateSerializer(serializers.ModelSerializer):
    """模板序列化器"""
    
    class Meta:
        model = Template
        fields = '__all__'


class TemplateRenderSerializer(serializers.Serializer):
    """模板渲染序列化器"""
    variables = serializers.DictField(required=True)


class ScriptSerializer(serializers.ModelSerializer):
    """脚本序列化器"""
    
    class Meta:
        model = Script
        fields = '__all__'
