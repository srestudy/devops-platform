from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from common.exceptions import CustomAPIException
from .models import Release
from .serializers import (
    ReleaseSerializer, ReleaseListSerializer, 
    ReleaseApproveSerializer, ReleaseDeploySerializer
)


class ReleaseViewSet(viewsets.ModelViewSet):
    """发布单管理"""
    queryset = Release.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['app', 'env', 'status', 'deploy_type']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ReleaseListSerializer
        return ReleaseSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(title__icontains=keyword) | queryset.filter(version__icontains=keyword)
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(status='draft')
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.status in ['deploying', 'success']:
            raise CustomAPIException('该发布单不可删除')
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """提交审批"""
        instance = self.get_object()
        if instance.status != 'draft':
            raise CustomAPIException('只有草稿状态可以提交审批')
        
        instance.status = 'pending'
        instance.save()
        return Response({'code': 'success', 'message': '已提交审批', 'data': None})
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """审批"""
        instance = self.get_object()
        if instance.status != 'pending':
            raise CustomAPIException('该发布单不在待审批状态')
        
        serializer = ReleaseApproveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        approved = serializer.validated_data['approved']
        instance.status = 'approved' if approved else 'rejected'
        instance.approver = request.user
        instance.approve_time = timezone.now()
        instance.approve_comment = serializer.validated_data.get('comment', '')
        instance.save()
        
        return Response({
            'code': 'success',
            'message': '审批通过' if approved else '已拒绝',
            'data': None
        })
    
    @action(detail=True, methods=['post'])
    def deploy(self, request, pk=None):
        """执行发布"""
        instance = self.get_object()
        if instance.status != 'approved':
            raise CustomAPIException('发布单未通过审批')
        
        # 记录上一版本
        # 这里简化处理，实际应该从CMDB或部署记录中获取
        
        instance.status = 'deploying'
        instance.deploy_time = timezone.now()
        instance.save()
        
        # 实际发布逻辑：调用Jenkins Job或执行脚本
        # 这里简化，仅更新状态
        
        return Response({'code': 'success', 'message': '发布已开始', 'data': None})
    
    @action(detail=True, methods=['post'])
    def rollback(self, request, pk=None):
        """回滚"""
        instance = self.get_object()
        if instance.status not in ['success', 'failure']:
            raise CustomAPIException('当前状态不可回滚')
        
        instance.status = 'rolled_back'
        instance.save()
        
        return Response({'code': 'success', 'message': '已回滚', 'data': None})
