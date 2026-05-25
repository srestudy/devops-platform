import paramiko
import socket
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import BusinessLine, Product, App, Environment, Host, AppHostMapping, AppConfig, AppDependency
from .serializers import (
    BusinessLineSerializer, ProductSerializer, AppSerializer,
    EnvironmentSerializer, HostSerializer, AppHostMappingSerializer,
    AppConfigSerializer, AppDependencySerializer
)


class BusinessLineViewSet(viewsets.ModelViewSet):
    queryset = BusinessLine.objects.filter(is_deleted=False)
    serializer_class = BusinessLineSerializer
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_deleted=False)
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['business_line']
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class AppViewSet(viewsets.ModelViewSet):
    queryset = App.objects.filter(is_deleted=False)
    serializer_class = AppSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['product', 'app_type', 'status']
    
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
    
    @action(detail=False, methods=['get'])
    def topology(self, request):
        """应用依赖拓扑图数据"""
        apps = App.objects.filter(is_deleted=False, status=True)
        deps = AppDependency.objects.filter(is_deleted=False).select_related('source_app', 'target_app')
        
        nodes = []
        app_map = {}
        for app in apps:
            app_map[app.id] = len(nodes)
            nodes.append({
                'id': app.id,
                'name': app.name,
                'code': app.code,
                'app_type': app.app_type,
                'symbolSize': 50,
            })
        
        links = []
        for dep in deps:
            if dep.source_app_id in app_map and dep.target_app_id in app_map:
                links.append({
                    'source': dep.source_app_id,
                    'target': dep.target_app_id,
                    'dep_type': dep.dep_type,
                    'description': dep.description,
                })
        
        return Response({'nodes': nodes, 'links': links})
    
    @action(detail=True, methods=['get'])
    def dashboard(self, request, pk=None):
        """应用详情仪表盘数据聚合"""
        app = self.get_object()
        
        # 关联主机
        mappings = AppHostMapping.objects.filter(app=app, is_deleted=False).select_related('env', 'host')
        hosts_data = []
        env_host_count = {}
        for m in mappings:
            hosts_data.append({
                'id': m.host.id,
                'name': m.host.name,
                'ip': m.host.ip,
                'env_id': m.env.id,
                'env_name': m.env.name,
                'deploy_path': m.deploy_path,
                'os_type': m.host.os_type,
                'status': m.host.status,
            })
            env_host_count[m.env.name] = env_host_count.get(m.env.name, 0) + 1
        
        # 配置变量
        configs = AppConfig.objects.filter(app=app, is_deleted=False).select_related('env')
        configs_data = []
        env_config_count = {}
        for c in configs:
            configs_data.append({
                'id': c.id,
                'key': c.key,
                'value': c.value if not c.is_sensitive else '******',
                'config_type': c.config_type,
                'env_name': c.env.name if c.env else '全局',
                'is_sensitive': c.is_sensitive,
            })
            env_name = c.env.name if c.env else '全局'
            env_config_count[env_name] = env_config_count.get(env_name, 0) + 1
        
        # 关联环境
        envs = app.environments.filter(status=True)
        
        data = {
            'app': AppSerializer(app).data,
            'environments': [{'id': e.id, 'name': e.name, 'env_type': e.env_type} for e in envs],
            'hosts': hosts_data,
            'configs': configs_data,
            'stats': {
                'host_count': len(hosts_data),
                'config_count': len(configs_data),
                'env_count': envs.count(),
                'env_host_distribution': env_host_count,
                'env_config_distribution': env_config_count,
            }
        }
        return Response(data)


class EnvironmentViewSet(viewsets.ModelViewSet):
    queryset = Environment.objects.filter(is_deleted=False)
    serializer_class = EnvironmentSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['env_type', 'status']
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class HostViewSet(viewsets.ModelViewSet):
    queryset = Host.objects.filter(is_deleted=False)
    serializer_class = HostSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['os_type', 'status', 'environment']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(name__icontains=keyword) | queryset.filter(ip__icontains=keyword)
        tags = self.request.query_params.get('tags')
        if tags:
            tag_list = [t.strip() for t in tags.split(',') if t.strip()]
            for tag in tag_list:
                queryset = queryset.filter(tags__contains=tag)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=True, methods=['post'])
    def ssh_test(self, request, pk=None):
        """单主机SSH连接测试"""
        host = self.get_object()
        result = _test_ssh_connection(host)
        return Response(result)
    
    @action(detail=False, methods=['post'])
    def batch_ssh_test(self, request):
        """批量SSH连接测试"""
        host_ids = request.data.get('host_ids', [])
        if not host_ids:
            return Response({'detail': '请选择主机'}, status=400)
        
        hosts = Host.objects.filter(id__in=host_ids, is_deleted=False)
        results = []
        for host in hosts:
            result = _test_ssh_connection(host)
            results.append(result)
        
        success_count = sum(1 for r in results if r['success'])
        return Response({
            'results': results,
            'total': len(results),
            'success': success_count,
            'failed': len(results) - success_count,
        })
    
    @action(detail=False, methods=['post'])
    def batch_import(self, request):
        """批量导入主机"""
        hosts_data = request.data.get('hosts', [])
        if not hosts_data or not isinstance(hosts_data, list):
            return Response({'detail': 'hosts参数应为列表'}, status=400)
        
        created = []
        errors = []
        for idx, item in enumerate(hosts_data):
            serializer = self.get_serializer(data=item)
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
            else:
                errors.append({'index': idx, 'item': item, 'errors': serializer.errors})
        
        return Response({
            'created': len(created),
            'errors': len(errors),
            'error_details': errors,
        })


class AppHostMappingViewSet(viewsets.ModelViewSet):
    queryset = AppHostMapping.objects.filter(is_deleted=False)
    serializer_class = AppHostMappingSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['app', 'env', 'host']
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})


class AppDependencyViewSet(viewsets.ModelViewSet):
    queryset = AppDependency.objects.filter(is_deleted=False)
    serializer_class = AppDependencySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['source_app', 'target_app', 'dep_type']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(source_app__name__icontains=keyword) | queryset.filter(target_app__name__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    def create(self, request, *args, **kwargs):
        """创建依赖时检查循环依赖"""
        source_app = request.data.get('source_app')
        target_app = request.data.get('target_app')
        if source_app == target_app:
            return Response({'detail': '不能依赖自身'}, status=400)
        # 简单循环检测：检查target_app是否已依赖source_app
        if AppDependency.objects.filter(source_app=target_app, target_app=source_app, is_deleted=False).exists():
            return Response({'detail': '检测到循环依赖'}, status=400)
        return super().create(request, *args, **kwargs)


class AppConfigViewSet(viewsets.ModelViewSet):
    queryset = AppConfig.objects.filter(is_deleted=False)
    serializer_class = AppConfigSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['app', 'env', 'config_type']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(key__icontains=keyword) | queryset.filter(value__icontains=keyword)
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({'code': 'success', 'message': '删除成功', 'data': None})
    
    @action(detail=False, methods=['post'])
    def batch_create(self, request):
        """批量创建配置变量"""
        app_id = request.data.get('app')
        configs = request.data.get('configs', [])
        if not app_id or not configs:
            return Response({'detail': '参数错误'}, status=400)
        
        created = []
        errors = []
        for item in configs:
            item['app'] = app_id
            serializer = self.get_serializer(data=item)
            if serializer.is_valid():
                serializer.save()
                created.append(serializer.data)
            else:
                errors.append({'item': item, 'errors': serializer.errors})
        
        return Response({
            'created': len(created),
            'errors': errors,
        })


def _test_ssh_connection(host):
    """测试SSH连接"""
    result = {
        'host_id': host.id,
        'name': host.name,
        'ip': host.ip,
        'port': host.port,
        'success': False,
        'message': '',
        'latency_ms': 0,
    }
    
    try:
        import time
        start = time.time()
        
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        # 尝试连接（使用通用凭据测试连通性，实际使用需要配置账号密码）
        # 这里先做端口连通性测试
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((host.ip, host.port))
        sock.close()
        
        latency = round((time.time() - start) * 1000, 2)
        result['success'] = True
        result['message'] = f'SSH端口连通（{host.port}）'
        result['latency_ms'] = latency
        client.close()
        
    except socket.timeout:
        result['message'] = '连接超时（5s）'
    except ConnectionRefusedError:
        result['message'] = '连接被拒绝，SSH端口未开放'
    except Exception as e:
        result['message'] = f'连接失败: {str(e)}'
    
    return result
