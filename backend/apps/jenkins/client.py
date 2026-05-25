import requests
from requests.auth import HTTPBasicAuth
import logging
from django.core.cache import cache

logger = logging.getLogger('apps.jenkins')


class JenkinsClient:
    """Jenkins 客户端封装（使用 requests 实现）"""
    
    def __init__(self, server: 'JenkinsServer'):
        self.server = server
        self.base_url = server.url.rstrip('/')
        self.auth = HTTPBasicAuth(server.username, server.token)
    
    def _request(self, method, path, **kwargs):
        """发送请求"""
        url = f"{self.base_url}{path}"
        kwargs.setdefault('auth', self.auth)
        kwargs.setdefault('timeout', 30)
        response = requests.request(method, url, **kwargs)
        return response
    
    def test_connection(self):
        """测试连接"""
        try:
            logger.info(f'Testing Jenkins connection: url={self.base_url}, username={self.server.username}')
            response = self._request('GET', '/api/json')
            if response.status_code == 200:
                data = response.json()
                version = data.get('mode', 'Unknown')
                logger.info(f'Jenkins connection success: version={version}')
                return True, version
            else:
                msg = f"HTTP {response.status_code}"
                logger.error(f'Jenkins connection failed: {msg}')
                return False, msg
        except Exception as e:
            logger.error(f'Jenkins connection failed: {e}')
            return False, str(e)
    
    def get_jobs(self):
        """获取所有 Job"""
        response = self._request('GET', '/api/json?tree=jobs[name,url,color,displayName]')
        if response.status_code == 200:
            data = response.json()
            return data.get('jobs', [])
        raise JenkinsConnectionError(f'获取Job列表失败: HTTP {response.status_code}')
    
    def get_job_info(self, job_name):
        """获取 Job 信息"""
        response = self._request('GET', f'/job/{job_name}/api/json')
        if response.status_code == 200:
            return response.json()
        raise JenkinsConnectionError(f'获取Job信息失败: HTTP {response.status_code}')
    
    def build_job(self, job_name, parameters=None):
        """触发构建"""
        if parameters:
            response = self._request('POST', f'/job/{job_name}/buildWithParameters', data=parameters)
        else:
            response = self._request('POST', f'/job/{job_name}/build')
        if response.status_code in [200, 201]:
            return response.headers.get('Location', 'Build triggered')
        raise JenkinsConnectionError(f'触发构建失败: HTTP {response.status_code}')
    
    def get_build_info(self, job_name, build_number):
        """获取构建信息"""
        response = self._request('GET', f'/job/{job_name}/{build_number}/api/json')
        if response.status_code == 200:
            return response.json()
        raise JenkinsConnectionError(f'获取构建信息失败: HTTP {response.status_code}')
    
    def get_build_console(self, job_name, build_number):
        """获取构建日志"""
        response = self._request('GET', f'/job/{job_name}/{build_number}/consoleText')
        if response.status_code == 200:
            return response.text
        raise JenkinsConnectionError(f'获取构建日志失败: HTTP {response.status_code}')
    
    def create_job(self, job_name, config_xml):
        """创建 Job"""
        response = self._request('POST', f'/createItem?name={job_name}', data=config_xml, headers={'Content-Type': 'application/xml'})
        if response.status_code not in [200, 201]:
            raise JenkinsConnectionError(f'创建Job失败: HTTP {response.status_code}')
    
    def reconfig_job(self, job_name, config_xml):
        """更新 Job 配置"""
        response = self._request('POST', f'/job/{job_name}/config.xml', data=config_xml, headers={'Content-Type': 'application/xml'})
        if response.status_code != 200:
            raise JenkinsConnectionError(f'更新Job配置失败: HTTP {response.status_code}')
    
    def delete_job(self, job_name):
        """删除 Job"""
        response = self._request('POST', f'/job/{job_name}/doDelete')
        if response.status_code not in [200, 201]:
            raise JenkinsConnectionError(f'删除Job失败: HTTP {response.status_code}')
    
    def get_queue_info(self):
        """获取队列信息"""
        response = self._request('GET', '/api/json?tree=queueItems[task[name],inQueueSince]')
        if response.status_code == 200:
            data = response.json()
            return data.get('queueItems', [])
        raise JenkinsConnectionError(f'获取队列信息失败: HTTP {response.status_code}')
    
    def stop_build(self, job_name, build_number):
        """停止构建"""
        response = self._request('POST', f'/job/{job_name}/{build_number}/stop')
        if response.status_code not in [200, 201, 302]:
            # 尝试使用 doKill 方法
            response = self._request('POST', f'/job/{job_name}/{build_number}/doKill')
            if response.status_code not in [200, 201, 302]:
                raise JenkinsConnectionError(f'停止构建失败: HTTP {response.status_code}')


class JenkinsConnectionError(Exception):
    pass
