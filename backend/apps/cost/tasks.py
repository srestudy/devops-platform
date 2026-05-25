import logging
from celery import shared_task
from .models import CloudAccount, CloudResource

logger = logging.getLogger('apps.cost')


@shared_task
def sync_cloud_resources(account_id):
    """同步云资源（占位实现，实际对接云厂商SDK）"""
    try:
        account = CloudAccount.objects.get(id=account_id, status=True, is_deleted=False)
    except CloudAccount.DoesNotExist:
        logger.error(f'云账号不存在: {account_id}')
        return
    
    logger.info(f'开始同步云资源: {account.name} ({account.provider})')
    
    # 这里应该对接云厂商SDK获取真实资源
    # 阿里云: aliyun-python-sdk-ecs
    # 腾讯云: tencentcloud-sdk-python
    # AWS: boto3
    
    # 占位: 模拟同步几个资源
    demo_resources = [
        {'resource_id': f'{account.provider}-ecs-001', 'resource_name': f'{account.name} 生产服务器-1', 'resource_type': 'ecs', 'region': account.region, 'monthly_cost': 500},
        {'resource_id': f'{account.provider}-ecs-002', 'resource_name': f'{account.name} 生产服务器-2', 'resource_type': 'ecs', 'region': account.region, 'monthly_cost': 500},
        {'resource_id': f'{account.provider}-rds-001', 'resource_name': f'{account.name} 主数据库', 'resource_type': 'rds', 'region': account.region, 'monthly_cost': 1200},
        {'resource_id': f'{account.provider}-slb-001', 'resource_name': f'{account.name} 负载均衡', 'resource_type': 'slb', 'region': account.region, 'monthly_cost': 100},
    ]
    
    for res in demo_resources:
        CloudResource.objects.update_or_create(
            account=account,
            resource_id=res['resource_id'],
            defaults={
                'resource_name': res['resource_name'],
                'resource_type': res['resource_type'],
                'region': res['region'],
                'monthly_cost': res['monthly_cost'],
                'status': 'running',
            }
        )
    
    logger.info(f'云资源同步完成: {account.name}, 共 {len(demo_resources)} 个资源')
    return {'account': account.name, 'synced': len(demo_resources)}


@shared_task
def sync_cost_bills():
    """同步账单（占位实现）"""
    from django.utils import timezone
    from decimal import Decimal
    
    logger.info('开始同步账单')
    accounts = CloudAccount.objects.filter(status=True, is_deleted=False)
    total = 0
    
    for account in accounts:
        # 占位: 为每个账号生成模拟账单
        resources = CloudResource.objects.filter(account=account, is_deleted=False)
        for res in resources:
            CostBill.objects.update_or_create(
                account=account,
                resource=res,
                bill_date=timezone.now().date(),
                defaults={
                    'product_name': res.get_resource_type_display(),
                    'amount': Decimal(str(res.monthly_cost / 30)),
                    'currency': 'CNY',
                }
            )
            total += 1
    
    logger.info(f'账单同步完成: 共 {total} 条')
    return {'total': total}


@shared_task
def check_budget_alert():
    """检查预算预警"""
    from django.utils import timezone
    from decimal import Decimal
    from apps.alert.tasks import trigger_alert
    
    budgets = Budget.objects.filter(status=True, is_deleted=False)
    now = timezone.now()
    current_month = now.strftime('%Y-%m')
    
    for budget in budgets:
        queryset = CostBill.objects.filter(bill_date__startswith=current_month)
        
        if budget.apps.exists():
            queryset = queryset.filter(app__in=budget.apps.all())
        if budget.envs.exists():
            queryset = queryset.filter(env__in=budget.envs.all())
        if budget.accounts.exists():
            queryset = queryset.filter(account__in=budget.accounts.all())
        
        used = queryset.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        percent = float(used) / float(budget.amount) * 100 if budget.amount else 0
        
        if percent >= budget.alert_threshold:
            trigger_alert.delay('budget_exceed', {
                'title': f'预算预警: {budget.name}',
                'content': f'预算 {budget.name} 已使用 {percent:.1f}%，当前费用 {float(used):.2f} 元，预算 {float(budget.amount):.2f} 元。'
            })
            logger.warning(f'预算预警触发: {budget.name}, 使用率 {percent:.1f}%')
    
    return {'checked': budgets.count()}
