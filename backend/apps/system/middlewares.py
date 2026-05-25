import time
import json
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse
from django.conf import settings
from rest_framework import status
from .models import IPWhitelist, OperationLog


class IPWhitelistMiddleware(MiddlewareMixin):
    """IP白名单中间件"""
    
    # 排除的路径
    EXCLUDE_PATHS = [
        '/admin/',
    ]
    
    def process_request(self, request):
        # 检查是否排除
        for path in self.EXCLUDE_PATHS:
            if request.path.startswith(path):
                return None
        
        # 获取真实IP
        ip = self.get_client_ip(request)
        
        # 检查全局白名单
        global_whitelist = IPWhitelist.objects.filter(
            type='global', status=True, is_deleted=False
        ).values_list('ip', flat=True)
        
        if global_whitelist.exists() and ip not in list(global_whitelist):
            return JsonResponse(
                {'code': 'ip_forbidden', 'message': 'IP不在白名单中', 'data': None},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # 如果已登录，检查用户白名单
        if request.user and request.user.is_authenticated:
            user_whitelist = IPWhitelist.objects.filter(
                type='user', user=request.user, status=True, is_deleted=False
            ).values_list('ip', flat=True)
            
            if user_whitelist.exists() and ip not in list(user_whitelist):
                return JsonResponse(
                    {'code': 'ip_forbidden', 'message': '您的IP不在白名单中', 'data': None},
                    status=status.HTTP_403_FORBIDDEN
                )
        
        request.client_ip = ip
        return None
    
    def get_client_ip(self, request):
        """获取客户端真实IP"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class OperationLogMiddleware(MiddlewareMixin):
    """操作日志中间件"""
    
    # 排除的路径和方法
    EXCLUDE_PATHS = [
        '/admin/',
        '/static/',
        '/media/',
    ]
    EXCLUDE_METHODS = ['GET', 'HEAD', 'OPTIONS']
    
    def process_request(self, request):
        request._start_time = time.time()
        return None
    
    def process_response(self, request, response):
        # 检查排除
        for path in self.EXCLUDE_PATHS:
            if request.path.startswith(path):
                return response
        
        if request.method in self.EXCLUDE_METHODS:
            return response
        
        # 计算耗时
        duration = time.time() - getattr(request, '_start_time', time.time())
        
        # 获取请求体
        try:
            request_body = json.loads(request.body.decode('utf-8')) if request.body else {}
            # 脱敏处理
            if isinstance(request_body, dict):
                for key in ['password', 'old_password', 'new_password', 'token']:
                    if key in request_body:
                        request_body[key] = '******'
            request_body = json.dumps(request_body, ensure_ascii=False)
        except:
            request_body = ''
        
        # 解析模块和动作
        path_parts = request.path.strip('/').split('/')
        module = path_parts[1] if len(path_parts) > 1 else 'unknown'
        action = self.get_action(request.method)
        
        # 保存日志
        try:
            OperationLog.objects.create(
                user=request.user if request.user.is_authenticated else None,
                module=module,
                action=action,
                description=f"{action}{module}",
                request_method=request.method,
                request_path=request.path,
                request_body=request_body[:2000],
                response_code=response.status_code,
                ip=getattr(request, 'client_ip', self.get_client_ip(request)),
                user_agent=request.META.get('HTTP_USER_AGENT', '')[:512],
                duration=round(duration, 3)
            )
        except Exception:
            pass
        
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '')
    
    def get_action(self, method):
        actions = {
            'POST': '创建',
            'PUT': '更新',
            'PATCH': '部分更新',
            'DELETE': '删除',
        }
        return actions.get(method, '操作')
