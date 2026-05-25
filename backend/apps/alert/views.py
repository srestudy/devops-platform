from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import AlertChannel, AlertRule, AlertHistory
from .serializers import AlertChannelSerializer, AlertRuleSerializer, AlertHistorySerializer
from .tasks import send_alert_task


class AlertChannelViewSet(viewsets.ModelViewSet):
    queryset = AlertChannel.objects.filter(is_deleted=False)
    serializer_class = AlertChannelSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['channel_type', 'status']
    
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
    def test(self, request, pk=None):
        """测试告警渠道"""
        instance = self.get_object()
        try:
            send_alert_task.delay(
                channel_id=instance.id,
                title='测试告警',
                content='这是一条测试消息，来自 DevOps 平台。'
            )
            return Response({'code': 'success', 'message': '测试消息已发送', 'data': None})
        except Exception as e:
            return Response({'code': 'error', 'message': f'发送失败: {e}', 'data': None})


class AlertRuleViewSet(viewsets.ModelViewSet):
    queryset = AlertRule.objects.filter(is_deleted=False)
    serializer_class = AlertRuleSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['rule_type', 'status']
    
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


class AlertHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AlertHistory.objects.all()
    serializer_class = AlertHistorySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['rule', 'channel', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(title__icontains=keyword)
        return queryset
