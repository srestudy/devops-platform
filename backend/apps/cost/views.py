from decimal import Decimal
from django.db.models import Sum, Count
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from common.exceptions import CustomAPIException
from .models import CloudAccount, CloudResource, CostBill, Budget
from .serializers import (
    CloudAccountSerializer, CloudAccountListSerializer,
    CloudResourceSerializer, CostBillSerializer, BudgetSerializer
)


class CloudAccountViewSet(viewsets.ModelViewSet):
    queryset = CloudAccount.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['provider', 'status']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CloudAccountListSerializer
        return CloudAccountSerializer
    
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
    def sync(self, request, pk=None):
        """同步云资源"""
        from .tasks import sync_cloud_resources
        sync_cloud_resources.delay(pk)
        return Response({'code': 'success', 'message': '同步任务已启动', 'data': None})


class CloudResourceViewSet(viewsets.ModelViewSet):
    queryset = CloudResource.objects.filter(is_deleted=False)
    serializer_class = CloudResourceSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['account', 'resource_type', 'status', 'app', 'env']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(resource_name__icontains=keyword) | queryset.filter(resource_id__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class CostBillViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CostBill.objects.all()
    serializer_class = CostBillSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['account', 'app', 'env', 'bill_date']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(product_name__icontains=keyword)
        return queryset
    
    @action(detail=False, methods=['get'])
    def overview(self, request):
        """成本概览"""
        now = timezone.now()
        current_month = now.strftime('%Y-%m')
        
        # 本月总费用
        monthly_bills = CostBill.objects.filter(bill_date__startswith=current_month)
        total_monthly = monthly_bills.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # 资源总数
        total_resources = CloudResource.objects.filter(is_deleted=False).count()
        
        # 账号总数
        total_accounts = CloudAccount.objects.filter(is_deleted=False).count()
        
        # 近6个月趋势
        trend = []
        for i in range(5, -1, -1):
            month = (now.replace(day=1) - timezone.timedelta(days=i*30)).strftime('%Y-%m')
            amt = CostBill.objects.filter(bill_date__startswith=month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
            trend.append({'month': month, 'amount': float(amt)})
        
        # 费用Top10资源
        top_resources = CloudResource.objects.filter(is_deleted=False).order_by('-monthly_cost')[:10]
        top_list = [{'name': r.resource_name, 'type': r.resource_type, 'cost': float(r.monthly_cost)} for r in top_resources]
        
        # 按应用分摊
        by_app = []
        apps = CostBill.objects.filter(bill_date__startswith=current_month, app__isnull=False).values('app__name').annotate(amount=Sum('amount'))
        for item in apps:
            by_app.append({'app': item['app__name'] or '未归属', 'amount': float(item['amount'] or 0)})
        
        return Response({
            'code': 'success',
            'message': 'ok',
            'data': {
                'total_monthly': float(total_monthly),
                'total_resources': total_resources,
                'total_accounts': total_accounts,
                'trend': trend,
                'top_resources': top_list,
                'by_app': by_app,
            }
        })


class BudgetViewSet(viewsets.ModelViewSet):
    queryset = Budget.objects.filter(is_deleted=False)
    serializer_class = BudgetSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['period', 'status']
    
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
    
    @action(detail=True, methods=['get'])
    def usage(self, request, pk=None):
        """查看预算使用情况"""
        instance = self.get_object()
        now = timezone.now()
        current_month = now.strftime('%Y-%m')
        
        # 计算当前周期费用
        queryset = CostBill.objects.filter(bill_date__startswith=current_month)
        
        if instance.apps.exists():
            queryset = queryset.filter(app__in=instance.apps.all())
        if instance.envs.exists():
            queryset = queryset.filter(env__in=instance.envs.all())
        if instance.accounts.exists():
            queryset = queryset.filter(account__in=instance.accounts.all())
        
        used = queryset.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        percent = float(used) / float(instance.amount) * 100 if instance.amount else 0
        
        return Response({
            'code': 'success',
            'message': 'ok',
            'data': {
                'budget': float(instance.amount),
                'used': float(used),
                'remaining': float(instance.amount - used),
                'percent': round(percent, 2),
                'alert': percent >= instance.alert_threshold,
            }
        })
