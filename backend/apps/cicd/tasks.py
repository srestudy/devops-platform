import time
import redis
from celery import shared_task
from django.conf import settings
from django.utils import timezone

from apps.jenkins.client import JenkinsClient
from .models import Job, Build

redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    db=settings.REDIS_DB,
    password=settings.REDIS_PASSWORD,
    decode_responses=True
)


@shared_task(bind=True, max_retries=360, default_retry_delay=10)
def poll_build_status(self, build_id):
    """轮询 Jenkins Build 状态"""
    try:
        build = Build.objects.get(id=build_id)
    except Build.DoesNotExist:
        return
    
    if build.status not in ['pending', 'running']:
        return
    
    job = build.job
    client = JenkinsClient(job.jenkins_server)
    
    try:
        build_info = client.get_build_info(job.jenkins_job_name, build.build_number)
        jenkins_status = build_info.get('result')
        
        # 获取增量日志
        console = client.get_build_console(job.jenkins_job_name, build.build_number)
        build.console_output = console
        build.save(update_fields=['console_output'])
        
        if jenkins_status:
            # 构建完成
            final_status = 'success' if jenkins_status == 'SUCCESS' else ('failure' if jenkins_status == 'FAILURE' else 'aborted')
            build.status = final_status
            build.end_time = timezone.now()
            if build.start_time:
                build.duration = round((build.end_time - build.start_time).total_seconds(), 2)
            build.save()
            
            # 释放锁
            lock_key = redis_client.get(f"cicd:build:{build.id}:lock")
            if lock_key:
                redis_client.delete(lock_key)
                redis_client.delete(f"cicd:build:{build.id}:lock")
            
            return {'status': final_status, 'build_id': build_id}
        else:
            # 构建中，继续轮询
            raise self.retry(countdown=5)
    except Exception as exc:
        # 如果是构建中的正常轮询，继续重试
        if build.status == 'running':
            raise self.retry(countdown=5, exc=exc)
        raise
