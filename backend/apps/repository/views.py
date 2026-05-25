from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from jinja2 import Template as JinjaTemplate

from common.exceptions import CustomAPIException
from .models import Template, Script
from .serializers import TemplateSerializer, ScriptSerializer, TemplateRenderSerializer


class TemplateViewSet(viewsets.ModelViewSet):
    """模板管理"""
    queryset = Template.objects.filter(is_deleted=False)
    serializer_class = TemplateSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['type', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=True, methods=['post'])
    def render(self, request, pk=None):
        """渲染模板"""
        instance = self.get_object()
        serializer = TemplateRenderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        try:
            jinja = JinjaTemplate(instance.content)
            result = jinja.render(**serializer.validated_data['variables'])
            return Response({'code': 'success', 'message': 'ok', 'data': result})
        except Exception as e:
            raise CustomAPIException(f'模板渲染失败: {e}')


class ScriptViewSet(viewsets.ModelViewSet):
    """脚本管理"""
    queryset = Script.objects.filter(is_deleted=False)
    serializer_class = ScriptSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['type', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
