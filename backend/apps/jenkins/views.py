from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from common.exceptions import CustomAPIException
from .models import JenkinsServer, JenkinsJob
from .serializers import JenkinsServerSerializer, JenkinsServerListSerializer, JenkinsJobSerializer
from .client import JenkinsClient


class JenkinsServerViewSet(viewsets.ModelViewSet):
    """Jenkins 服务器管理"""
    queryset = JenkinsServer.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']
    
    def get_serializer_class(self):
        action = getattr(self, 'action', None)
        if action == 'list':
            return JenkinsServerListSerializer
        if action in ['test_connection', 'jobs', 'sync_jobs']:
            return None  # 这些 action 不需要序列化器
        return JenkinsServerSerializer
    
    def get_serializer(self, *args, **kwargs):
        """重写以支持不需要序列化器的 action"""
        serializer_class = self.get_serializer_class()
        if serializer_class is None:
            return None
        kwargs['context'] = self.get_serializer_context()
        return serializer_class(*args, **kwargs)
    
    def get_authenticators(self):
        """根据 action 决定是否需要认证"""
        if getattr(self, 'action', None) == 'test_connection':
            return []
        return super().get_authenticators()
    
    def get_permissions(self):
        """根据 action 决定权限"""
        if getattr(self, 'action', None) == 'test_connection':
            return [AllowAny()]
        return super().get_permissions()
    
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
    def test_connection(self, request, pk=None):
        """测试连接"""
        instance = self.get_object()
        client = JenkinsClient(instance)
        success, msg = client.test_connection()
        if success:
            return Response({'code': 'success', 'message': f'连接成功，Jenkins版本: {msg}'})
        return Response({'code': 'error', 'message': f'连接失败: {msg}'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def jobs(self, request, pk=None):
        """获取 Jenkins 上的 Job 列表"""
        instance = self.get_object()
        client = JenkinsClient(instance)
        try:
            jobs = client.get_jobs()
            return Response({'code': 'success', 'message': 'ok', 'data': jobs})
        except Exception as e:
            raise CustomAPIException(f'获取Job列表失败: {e}')
    
    @action(detail=True, methods=['post'])
    def sync_jobs(self, request, pk=None):
        """同步 Jenkins Job 到本地数据库"""
        instance = self.get_object()
        client = JenkinsClient(instance)
        try:
            remote_jobs = client.get_jobs()
            synced_count = 0
            for job_data in remote_jobs:
                JenkinsJob.objects.update_or_create(
                    server=instance,
                    remote_name=job_data.get('name'),
                    defaults={
                        'name': job_data.get('displayName', job_data.get('name')),
                        'url': job_data.get('url', ''),
                        'is_enabled': job_data.get('color') != 'disabled',
                    }
                )
                synced_count += 1
            
            # 更新已有但远程已删除的Job状态
            remote_names = [j.get('name') for j in remote_jobs]
            JenkinsJob.objects.filter(server=instance).exclude(
                remote_name__in=remote_names
            ).update(is_enabled=False)
            
            return Response({
                'code': 'success',
                'message': f'同步成功，共同步 {synced_count} 个Job',
                'data': {'synced_count': synced_count}
            })
        except Exception as e:
            raise CustomAPIException(f'同步Job失败: {e}')


class JenkinsJobViewSet(viewsets.ReadOnlyModelViewSet):
    """Jenkins Job 管理"""
    queryset = JenkinsJob.objects.filter(server__is_deleted=False)
    serializer_class = JenkinsJobSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['server', 'is_enabled']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        name = self.request.query_params.get('name')
        server_id = self.request.query_params.get('server')
        if server_id:
            queryset = queryset.filter(server_id=server_id)
        if name:
            queryset = queryset.filter(name__icontains=name)
        return queryset.order_by('-id')
    
    @action(detail=True, methods=['post'])
    def build(self, request, pk=None):
        """触发构建"""
        instance = self.get_object()
        client = JenkinsClient(instance.server)
        try:
            result = client.build_job(instance.remote_name, request.data)
            return Response({
                'code': 'success',
                'message': f'构建已触发: {result}',
                'data': result
            })
        except Exception as e:
            raise CustomAPIException(f'触发构建失败: {e}')
