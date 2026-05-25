import json
import logging
import requests
from celery import shared_task
from .models import AlertChannel, AlertHistory

logger = logging.getLogger('apps.alert')


def send_dingtalk(webhook_url, secret, title, content):
    """发送钉钉消息"""
    import time
    import hmac
    import hashlib
    import base64
    import urllib.parse
    
    timestamp = str(round(time.time() * 1000))
    string_to_sign = f'{timestamp}\n{secret}'
    hmac_code = hmac.new(secret.encode('utf-8'), string_to_sign.encode('utf-8'), digestmod=hashlib.sha256).digest()
    sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
    
    url = f'{webhook_url}&timestamp={timestamp}&sign={sign}'
    payload = {
        'msgtype': 'markdown',
        'markdown': {
            'title': title,
            'text': f'### {title}\n{content}'
        }
    }
    resp = requests.post(url, json=payload, timeout=10)
    return resp.json()


def send_wechat(webhook_url, title, content):
    """发送企业微信消息"""
    payload = {
        'msgtype': 'markdown',
        'markdown': {
            'content': f'**{title}**\n>{content}'
        }
    }
    resp = requests.post(webhook_url, json=payload, timeout=10)
    return resp.json()


def send_lark(webhook_url, secret, title, content):
    """发送飞书消息"""
    import time
    import hmac
    import hashlib
    import base64
    
    timestamp = str(int(time.time()))
    string_to_sign = f'{timestamp}\n{secret}'
    hmac_code = hmac.new(string_to_sign.encode('utf-8'), b'', digestmod=hashlib.sha256).digest()
    sign = base64.b64encode(hmac_code).decode('utf-8')
    
    payload = {
        'timestamp': timestamp,
        'sign': sign,
        'msg_type': 'interactive',
        'card': {
            'header': {'title': {'tag': 'plain_text', 'content': title}},
            'elements': [{'tag': 'div', 'text': {'tag': 'lark_md', 'content': content}}]
        }
    }
    resp = requests.post(webhook_url, json=payload, timeout=10)
    return resp.json()


def send_webhook(webhook_url, title, content):
    """发送通用 Webhook"""
    payload = {'title': title, 'content': content}
    resp = requests.post(webhook_url, json=payload, timeout=10)
    return resp.json()


@shared_task
def send_alert_task(channel_id, title, content):
    """发送告警任务"""
    try:
        channel = AlertChannel.objects.get(id=channel_id, status=True, is_deleted=False)
    except AlertChannel.DoesNotExist:
        logger.error(f'告警渠道不存在: {channel_id}')
        return
    
    config = channel.config
    result = None
    error_msg = ''
    
    try:
        if channel.channel_type == 'dingtalk':
            result = send_dingtalk(config.get('webhook'), config.get('secret'), title, content)
        elif channel.channel_type == 'wechat':
            result = send_wechat(config.get('webhook'), title, content)
        elif channel.channel_type == 'lark':
            result = send_lark(config.get('webhook'), config.get('secret'), title, content)
        elif channel.channel_type == 'webhook':
            result = send_webhook(config.get('url'), title, content)
        else:
            error_msg = f'不支持的渠道类型: {channel.channel_type}'
            
        # 记录告警历史
        AlertHistory.objects.create(
            rule_id=None,
            channel=channel,
            title=title,
            content=content,
            status='sent' if not error_msg else 'failed',
            error_msg=error_msg or json.dumps(result) if result else ''
        )
        
    except Exception as e:
        logger.error(f'发送告警失败: {e}')
        AlertHistory.objects.create(
            rule_id=None,
            channel=channel,
            title=title,
            content=content,
            status='failed',
            error_msg=str(e)
        )


@shared_task
def trigger_alert(rule_type, context):
    """触发告警规则"""
    from .models import AlertRule
    
    rules = AlertRule.objects.filter(rule_type=rule_type, status=True, is_deleted=False)
    for rule in rules:
        channels = rule.channels.filter(status=True, is_deleted=False)
        for channel in channels:
            title = context.get('title', '告警通知')
            content = context.get('content', '')
            send_alert_task.delay(channel.id, title, content)
