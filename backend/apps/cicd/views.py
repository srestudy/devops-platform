import time
import json
import logging
import threading
from contextlib import contextmanager
from typing import Optional, Union

import redis
from redis.cluster import RedisCluster
from redis.sentinel import Sentinel
from django.db import transaction
from django.http import StreamingHttpResponse
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from django.conf import settings
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken
from common.exceptions import CustomAPIException
from apps.jenkins.client import JenkinsClient, JenkinsConnectionError
from .models import Job, Build
from .serializers import (
    JobSerializer, JobListSerializer, BuildSerializer,
    BuildTriggerSerializer
)

logger = logging.getLogger('apps.cicd')


class RedisClientManager:
    """Redis 客户端管理器（支持单机/Sentinel/Cluster）"""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_client(self) -> Union[redis.Redis, RedisCluster]:
        """获取Redis客户端"""
        if self._client is not None:
            return self._client
        
        redis_mode = getattr(settings, 'REDIS_MODE', 'single')
        
        try:
            if redis_mode == 'cluster':
                self._client = self._create_cluster_client()
            elif redis_mode == 'sentinel':
                self._client = self._create_sentinel_client()
            else:
                self._client = self._create_single_client()
            
            # 测试连接
            self._client.ping()
            logger.info(f"[Redis] 连接成功，模式: {redis_mode}")
            
        except Exception as e:
            logger.error(f"[Redis] 连接失败: {e}")
            # 回退到单机模式
            self._client = self._create_single_client()
            logger.warning(f"[Redis] 已回退到单机模式")
        
        return self._client
    
    def _create_single_client(self) -> redis.Redis:
        """创建单机Redis客户端"""
        pool = redis.ConnectionPool(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            max_connections=getattr(settings, 'REDIS_MAX_CONNECTIONS', 20),
            socket_timeout=getattr(settings, 'REDIS_SOCKET_TIMEOUT', 5),
            socket_connect_timeout=getattr(settings, 'REDIS_SOCKET_CONNECT_TIMEOUT', 5),
        )
        return redis.Redis(connection_pool=pool)
    
    def _create_sentinel_client(self) -> redis.Redis:
        """创建Sentinel Redis客户端"""
        sentinels_str = getattr(settings, 'REDIS_SENTINELS', '')
        if not sentinels_str:
            logger.warning("[Redis] Sentinel模式未配置节点，使用单机模式")
            return self._create_single_client()
        
        sentinel_nodes = []
        for node in sentinels_str.split(','):
            host, port = node.strip().split(':')
            sentinel_nodes.append((host, int(port)))
        
        sentinel = Sentinel(sentinel_nodes, socket_timeout=3)
        service_name = getattr(settings, 'REDIS_SENTINEL_SERVICE_NAME', 'mymaster')
        password = settings.REDIS_PASSWORD
        
        # 获取主节点
        master = sentinel.master_for(
            service_name,
            redis_class=redis.Redis,
            password=password,
            decode_responses=True,
        )
        
        logger.info(f"[Redis] Sentinel连接成功，节点: {sentinel_nodes}, 服务名: {service_name}")
        return master
    
    def _create_cluster_client(self) -> RedisCluster:
        """创建Redis Cluster客户端"""
        cluster_nodes_str = getattr(settings, 'REDIS_CLUSTER_NODES', '')
        if not cluster_nodes_str:
            logger.warning("[Redis] Cluster模式未配置节点，使用单机模式")
            return self._create_single_client()
        
        startup_nodes = []
        for node in cluster_nodes_str.split(','):
            host, port = node.strip().split(':')
            startup_nodes.append({
                'host': host,
                'port': int(port),
                'password': settings.REDIS_PASSWORD,
            })
        
        client = RedisCluster(
            startup_nodes=startup_nodes,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            max_connections=getattr(settings, 'REDIS_MAX_CONNECTIONS', 20),
            socket_timeout=getattr(settings, 'REDIS_SOCKET_TIMEOUT', 5),
            socket_connect_timeout=getattr(settings, 'REDIS_SOCKET_CONNECT_TIMEOUT', 5),
            skip_full_coverage_check=True,
            read_from_replicas=False,
        )
        
        logger.info(f"[Redis] Cluster连接成功，节点: {startup_nodes}")
        return client
    
    def close(self):
        """关闭连接"""
        if self._client:
            try:
                self._client.close()
            except Exception:
                pass
            self._client = None


# 全局单例
redis_manager = RedisClientManager()


def get_redis_client() -> Union[redis.Redis, RedisCluster]:
    """获取Redis客户端（全局单例）"""
    return redis_manager.get_client()


class DistributedLock:
    """分布式锁封装"""
    
    def __init__(self, redis_client: redis.Redis, key: str, timeout: int = 3600):
        self.redis = redis_client
        self.key = f"cicd:lock:{key}"
        self.timeout = timeout
        self.acquired = False
    
    def acquire(self, blocking: bool = True, blocking_timeout: int = 10) -> bool:
        """获取锁"""
        if blocking:
            end_time = time.time() + blocking_timeout
            while time.time() < end_time:
                if self.redis.set(self.key, "1", nx=True, ex=self.timeout):
                    self.acquired = True
                    return True
                time.sleep(0.1)
            return False
        else:
            if self.redis.set(self.key, "1", nx=True, ex=self.timeout):
                self.acquired = True
                return True
            return False
    
    def release(self):
        """释放锁"""
        if self.acquired:
            self.redis.delete(self.key)
            self.acquired = False
    
    def __enter__(self):
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
        return False


@contextmanager
def build_lock(redis_client: redis.Redis, job_id: int, timeout: int = 3600):
    """构建锁上下文管理器"""
    lock_key = f"build:{job_id}"
    lock = DistributedLock(redis_client, lock_key, timeout)
    try:
        if not lock.acquire(blocking=False):
            raise CustomAPIException('该Job正在构建中，请等待', status_code=status.HTTP_429_TOO_MANY_REQUESTS)
        yield lock
    finally:
        lock.release()


def cleanup_build_resources(redis_client: redis.Redis, build_id: int):
    """清理构建相关资源"""
    try:
        # 清理锁
        lock_key = redis_client.get(f"cicd:build:{build_id}:lock")
        if lock_key:
            redis_client.delete(lock_key)
        redis_client.delete(f"cicd:build:{build_id}:lock")
        
        # 清理构建缓存
        redis_client.delete(f"cicd:build:{build_id}:status")
        redis_client.delete(f"cicd:build:{build_id}:progress")
    except Exception as e:
        logger.warning(f"清理构建资源失败: build_id={build_id}, error={e}")


class JobViewSet(viewsets.ModelViewSet):
    """Job管理"""
    queryset = Job.objects.filter(is_deleted=False)
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job_type', 'status', 'jenkins_server']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return JobListSerializer
        return JobSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
        return queryset
    
    def create(self, request, *args, **kwargs):
        """创建Job时，同步在Jenkins上创建Job"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        
        logger.info(f"[Job创建] 开始创建Job: name={instance.name}, jenkins_job={instance.jenkins_job_name}")
        
        # 在Jenkins上创建Job
        try:
            client = JenkinsClient(instance.jenkins_server)
            
            # 检查Job是否已存在
            try:
                existing_job = client.get_job_info(instance.jenkins_job_name)
                if existing_job:
                    raise CustomAPIException(f'Jenkins上已存在同名Job: {instance.jenkins_job_name}')
            except JenkinsConnectionError:
                pass  # Job不存在，继续创建
            
            # 如果有模板，使用模板的pipeline脚本
            if instance.template and hasattr(instance.template, 'pipeline_script') and instance.template.pipeline_script:
                config_xml = instance.template.pipeline_script
            else:
                config_xml = self._get_default_pipeline_config(instance)
            
            client.create_job(instance.jenkins_job_name, config_xml)
            logger.info(f"[Job创建] Jenkins Job创建成功: {instance.jenkins_job_name}")
            
        except CustomAPIException:
            instance.delete()
            raise
        except JenkinsConnectionError as e:
            instance.delete()
            logger.error(f"[Job创建] Jenkins连接失败: {e}")
            raise CustomAPIException(f'Jenkins连接失败: {e}')
        except Exception as e:
            instance.delete()
            logger.error(f"[Job创建] Jenkins创建Job失败: {e}")
            raise CustomAPIException(f'Jenkins创建Job失败: {e}')
        
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    def _get_default_pipeline_config(self, instance: Job) -> str:
        """获取默认流水线配置"""
        return f'''<?xml version='1.1' encoding='UTF-8'?>
<flow-definition plugin="workflow-job">
  <description>Created by DevOps Platform - {instance.name}</description>
  <keepDependencies>false</keepDependencies>
  <properties/>
  <definition class="org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition">
    <script>pipeline {{
    agent any
    stages {{
        stage('Init') {{
            steps {{
                echo 'Job: {instance.name}'
                echo 'Type: {instance.job_type}'
            }}
        }}
    }}
}}</script>
    <sandbox>true</sandbox>
  </definition>
  <triggers/>
  <disabled>false</disabled>
</flow-definition>'''
    
    def destroy(self, request, *args, **kwargs):
        """彻底删除Job及所有关联数据"""
        instance = self.get_object()
        job_id = instance.id
        job_name = instance.name
        jenkins_job_name = instance.jenkins_job_name
        
        logger.info(f"[Job删除] 开始删除Job: id={job_id}, name={job_name}")
        
        redis_client = get_redis_client()
        
        try:
            # 1. 删除Jenkins上的Job
            try:
                client = JenkinsClient(instance.jenkins_server)
                client.delete_job(jenkins_job_name)
                logger.info(f"[Job删除] Jenkins Job已删除: {jenkins_job_name}")
            except JenkinsConnectionError as e:
                logger.warning(f"[Job删除] Jenkins Job删除失败(可能不存在): {jenkins_job_name}, error={e}")
            except Exception as e:
                logger.warning(f"[Job删除] Jenkins Job删除异常: {jenkins_job_name}, error={e}")
            
            # 2. 清理所有关联的构建资源
            builds = Build.objects.filter(job_id=job_id)
            build_ids = list(builds.values_list('id', flat=True))
            
            for build_id in build_ids:
                cleanup_build_resources(redis_client, build_id)
            
            logger.info(f"[Job删除] 已清理 {len(build_ids)} 个构建记录的资源")
            
            # 3. 清理Job级别的锁
            redis_client.delete(f"cicd:lock:build:{job_id}")
            
            # 4. 删除所有构建记录（数据库层面）
            builds.delete()
            
            # 5. 软删除Job记录
            instance.is_deleted = True
            instance.save()
            
            logger.info(f"[Job删除] Job删除完成: id={job_id}, name={job_name}")
            
            return Response({
                'code': 'success',
                'message': f'Job [{job_name}] 已彻底删除',
                'data': {'deleted_builds': len(build_ids)}
            })
            
        except Exception as e:
            logger.error(f"[Job删除] 删除Job失败: id={job_id}, error={e}")
            raise CustomAPIException(f'删除Job失败: {e}')
    
    @action(detail=True, methods=['post'])
    def build(self, request, pk=None):
        """触发构建"""
        instance = self.get_object()
        
        logger.info(f"[构建触发] Job: {instance.name}, user: {request.user.username}")
        
        # 检查Job状态
        if not instance.status:
            raise CustomAPIException('该Job已禁用')
        
        redis_client = get_redis_client()
        
        # 使用分布式锁
        try:
            with build_lock(redis_client, instance.id) as lock:
                # 验证参数
                serializer = BuildTriggerSerializer(data=request.data)
                serializer.is_valid(raise_exception=True)
                params = serializer.validated_data.get('params', {})
                
                # 调用Jenkins构建
                try:
                    client = JenkinsClient(instance.jenkins_server)
                    
                    # 检查Job是否存在
                    try:
                        client.get_job_info(instance.jenkins_job_name)
                    except JenkinsConnectionError:
                        raise CustomAPIException(f'Jenkins Job不存在: {instance.jenkins_job_name}')
                    
                    # 触发构建
                    client.build_job(instance.jenkins_job_name, parameters=params)
                    
                except JenkinsConnectionError as e:
                    logger.error(f"[构建触发] Jenkins连接失败: {e}")
                    raise CustomAPIException(f'Jenkins连接失败: {e}')
                except Exception as e:
                    logger.error(f"[构建触发] 触发构建失败: {e}")
                    raise CustomAPIException(f'触发构建失败: {e}')
                
                # 等待Jenkins分配构建号
                time.sleep(1)
                
                # 获取构建号
                try:
                    job_info = client.get_job_info(instance.jenkins_job_name)
                    build_number = job_info.get('lastBuild', {}).get('number', 0)
                except Exception:
                    build_number = 1  # 默认值
                
                if build_number == 0:
                    raise CustomAPIException('获取构建号失败')
                
                # 创建构建记录（事务保证）
                with transaction.atomic():
                    build = Build.objects.create(
                        job=instance,
                        build_number=build_number,
                        status='running',
                        params=params,
                        start_time=timezone.now(),
                        triggered_by=request.user
                    )
                    
                    # 保存锁信息到Redis
                    redis_client.setex(
                        f"cicd:build:{build.id}:lock",
                        3600,
                        f"cicd:lock:build:{instance.id}"
                    )
                    
                    # 设置构建状态缓存
                    redis_client.setex(
                        f"cicd:build:{build.id}:status",
                        3600,
                        json.dumps({'status': 'running', 'start_time': timezone.now().isoformat()})
                    )
                
                # 启动 Celery 轮询任务
                try:
                    from .tasks import poll_build_status
                    poll_build_status.delay(build.id)
                    logger.info(f"[构建触发] Celery轮询任务已启动: build_id={build.id}")
                except Exception as e:
                    logger.warning(f"[构建触发] Celery任务启动失败: {e}")
                
                logger.info(f"[构建触发] 构建已开始: job={instance.name}, build=#{build_number}, id={build.id}")
                
                return Response({
                    'code': 'success',
                    'message': '构建已触发',
                    'data': {
                        'build_id': build.id,
                        'build_number': build_number,
                        'status': 'running'
                    }
                })
                
        except CustomAPIException:
            raise
        except Exception as e:
            logger.error(f"[构建触发] 异常: {e}")
            raise CustomAPIException(f'触发构建失败: {e}')
    
    @action(detail=True, methods=['post'])
    def rollback(self, request, pk=None):
        """回滚上一个成功构建"""
        instance = self.get_object()
        
        # 获取最近的成功构建
        last_success = Build.objects.filter(
            job=instance,
            status='success'
        ).order_by('-build_number').first()
        
        if not last_success:
            raise CustomAPIException('没有可回滚的成功构建')
        
        logger.info(f"[构建回滚] Job: {instance.name}, 回滚到 #{last_success.build_number}")
        
        # 触发构建，使用上次的参数
        params = last_success.params.copy()
        params['_rollback_from'] = last_success.build_number
        
        serializer = BuildTriggerSerializer(data={'params': params})
        serializer.is_valid(raise_exception=True)
        
        # 复用build接口
        return self.build(request)


class BuildViewSet(viewsets.ReadOnlyModelViewSet):
    """构建记录"""
    queryset = Build.objects.all()
    serializer_class = BuildSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['job', 'status']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        keyword = self.request.query_params.get('keyword')
        if keyword:
            queryset = queryset.filter(job__name__icontains=keyword)
        
        # 支持按时间范围过滤
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(start_time__gte=start_date)
        if end_date:
            queryset = queryset.filter(start_time__lte=end_date)
        
        return queryset
    
    def destroy(self, request, *args, **kwargs):
        """删除构建记录"""
        instance = self.get_object()
        build_id = instance.id
        
        redis_client = get_redis_client()
        cleanup_build_resources(redis_client, build_id)
        
        instance.delete()
        logger.info(f"[构建删除] 构建记录已删除: id={build_id}")
        
        return Response({'code': 'success', 'message': '删除成功'})
    
    @action(detail=True, methods=['get'])
    def logs(self, request, pk=None):
        """SSE 日志流"""
        # 认证处理
        token = request.query_params.get('token')
        if token:
            try:
                auth = JWTAuthentication()
                validated_token = auth.get_validated_token(token)
                request.user = auth.get_user(validated_token)
            except InvalidToken:
                return Response({'code': 'unauthorized', 'message': 'Token无效'}, status=status.HTTP_401_UNAUTHORIZED)
        elif not request.user or not request.user.is_authenticated:
            return Response({'code': 'unauthorized', 'message': '未认证'}, status=status.HTTP_401_UNAUTHORIZED)
        
        build = self.get_object()
        job = build.job
        
        logger.info(f"[日志获取] 构建: job={job.name}, build=#{build.build_number}")
        
        def event_stream():
            client = JenkinsClient(job.jenkins_server)
            last_offset = 0
            max_empty = 0
            consecutive_errors = 0
            start_time = time.time()
            
            try:
                while True:
                    try:
                        # 超时检查（构建超过2小时强制结束）
                        if time.time() - start_time > 7200:
                            yield f"data: {json.dumps({'type': 'error', 'content': '构建超时（2小时）'})}\n\n"
                            break
                        
                        # 获取构建信息
                        build_info = client.get_build_info(job.jenkins_job_name, build.build_number)
                        jenkins_status = build_info.get('result')
                        building = build_info.get('building', True)
                        
                        # 获取增量日志
                        console = client.get_build_console(job.jenkins_job_name, build.build_number)
                        
                        if len(console) > last_offset:
                            new_log = console[last_offset:]
                            last_offset = len(console)
                            
                            # 更新数据库（异步优化：每100条更新一次）
                            if last_offset % 5000 < 1000:
                                try:
                                    Build.objects.filter(id=build.id).update(
                                        console_output=console[-100000:]  # 保留最后100KB
                                    )
                                except Exception:
                                    pass
                            
                            yield f"data: {json.dumps({'type': 'log', 'content': new_log})}\n\n"
                            max_empty = 0
                            consecutive_errors = 0
                        else:
                            max_empty += 1
                        
                        # 构建完成判断
                        if jenkins_status or not building:
                            if jenkins_status is None and not building:
                                jenkins_status = 'SUCCESS'
                            
                            final_status = self._map_jenkins_status(jenkins_status)
                            
                            # 更新构建记录
                            try:
                                build.refresh_from_db()
                                build.status = final_status
                                build.end_time = timezone.now()
                                if build.start_time:
                                    build.duration = round((build.end_time - build.start_time).total_seconds(), 2)
                                build.save()
                                
                                # 清理资源
                                redis_client = get_redis_client()
                                cleanup_build_resources(redis_client, build.id)
                                
                            except Exception as e:
                                logger.warning(f"[日志] 更新构建状态失败: {e}")
                            
                            yield f"data: {json.dumps({'type': 'complete', 'status': final_status})}\n\n"
                            
                            logger.info(f"[日志] 构建完成: job={job.name}, build=#{build.build_number}, status={final_status}")
                            break
                        
                        # 动态等待时间
                        if max_empty > 60:
                            time.sleep(3)
                        elif max_empty > 20:
                            time.sleep(2)
                        else:
                            time.sleep(1)
                            
                    except JenkinsConnectionError as e:
                        consecutive_errors += 1
                        if consecutive_errors > 10:
                            yield f"data: {json.dumps({'type': 'error', 'content': f'Jenkins连接失败: {e}'})}\n\n"
                            break
                        yield f"data: {json.dumps({'type': 'log', 'content': f'[重连中...] {str(e)[:50]}'})}\n\n"
                        time.sleep(2)
                        
                    except Exception as e:
                        consecutive_errors += 1
                        if consecutive_errors > 5:
                            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
                            break
                        time.sleep(2)
                        
            except GeneratorExit:
                logger.info(f"[日志] 客户端断开连接: build_id={build.id}")
            finally:
                # 确保最终状态同步
                try:
                    if build.status == 'running':
                        build.refresh_from_db()
                        if build.status == 'running':
                            build.status = 'aborted'
                            build.end_time = timezone.now()
                            build.save()
                except Exception:
                    pass
        
        response = StreamingHttpResponse(event_stream(), content_type='text/event-stream')
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        response['Connection'] = 'keep-alive'
        return response
    
    def _map_jenkins_status(self, jenkins_status: str) -> str:
        """映射Jenkins状态到内部状态"""
        mapping = {
            'SUCCESS': 'success',
            'FAILURE': 'failure',
            'ABORTED': 'aborted',
            'UNSTABLE': 'failure',
            'NOT_BUILT': 'aborted',
        }
        return mapping.get(jenkins_status, 'failure')
    
    @action(detail=True, methods=['post'])
    def abort(self, request, pk=None):
        """取消构建"""
        build = self.get_object()
        job = build.job
        
        if build.status != 'running':
            raise CustomAPIException(f'构建状态不是运行中，当前状态: {build.status}')
        
        logger.info(f"[构建取消] job={job.name}, build=#{build.build_number}")
        
        redis_client = get_redis_client()
        
        try:
            client = JenkinsClient(job.jenkins_server)
            client.stop_build(job.jenkins_job_name, build.build_number)
            
            # 更新状态
            build.status = 'aborted'
            build.end_time = timezone.now()
            if build.start_time:
                build.duration = round((build.end_time - build.start_time).total_seconds(), 2)
            build.save()
            
            # 清理资源
            cleanup_build_resources(redis_client, build.id)
            
            logger.info(f"[构建取消] 成功: build_id={build.id}")
            
            return Response({'code': 'success', 'message': '构建已取消'})
            
        except JenkinsConnectionError:
            raise CustomAPIException('Jenkins连接失败')
        except Exception as e:
            logger.error(f"[构建取消] 失败: {e}")
            raise CustomAPIException(f'取消构建失败: {e}')
    
    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """重试构建"""
        build = self.get_object()
        job = build.job
        
        logger.info(f"[构建重试] job={job.name}, build=#{build.build_number}")
        
        # 触发新构建，使用原参数
        params = build.params.copy()
        params['_retry_from'] = build.build_number
        
        serializer = BuildTriggerSerializer(data={'params': params})
        serializer.is_valid(raise_exception=True)
        
        # 复用build接口
        from apps.cicd.views import JobViewSet
        job_viewset = JobViewSet()
        job_viewset.kwargs = {'pk': job.id}
        job_viewset.request = request
        
        # 直接创建新构建
        redis_client = get_redis_client()
        
        with build_lock(redis_client, job.id):
            client = JenkinsClient(job.jenkins_server)
            client.build_job(job.jenkins_job_name, parameters=params)
            
            time.sleep(1)
            job_info = client.get_job_info(job.jenkins_job_name)
            new_build_number = job_info.get('lastBuild', {}).get('number', 0)
            
            new_build = Build.objects.create(
                job=job,
                build_number=new_build_number,
                status='running',
                params=params,
                start_time=timezone.now(),
                triggered_by=request.user
            )
            
            redis_client.setex(f"cicd:build:{new_build.id}:lock", 3600, f"cicd:lock:build:{job.id}")
            
            return Response({
                'code': 'success',
                'message': '重试构建已触发',
                'data': {
                    'build_id': new_build.id,
                    'build_number': new_build_number,
                    'status': 'running'
                }
            })
