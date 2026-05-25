import request from '@/utils/request'

// Jenkins 服务器管理
export const getServers = (params?: any) => {
  return request.get('/jenkins/servers/', { params })
}

export const createServer = (data: any) => {
  // 转换字段名: api_token -> token
  const payload = { ...data }
  if (payload.api_token !== undefined) {
    payload.token = payload.api_token
    delete payload.api_token
  }
  return request.post('/jenkins/servers/', payload)
}

export const updateServer = (id: number, data: any) => {
  const payload = { ...data }
  if (payload.api_token !== undefined) {
    payload.token = payload.api_token
    delete payload.api_token
  }
  return request.put(`/jenkins/servers/${id}/`, payload)
}

export const deleteServer = (id: number) => {
  return request.delete(`/jenkins/servers/${id}/`)
}

export const testServer = (id: number) => {
  return request.post(`/jenkins/servers/${id}/test_connection/`)
}

// Jenkins Job 管理
export const getJobs = (params?: any) => {
  return request.get('/jenkins/jobs/', { params })
}

export const syncJobs = () => {
  return request.post('/jenkins/jobs/sync/')
}

export const triggerBuild = (jobId: number, params?: any) => {
  return request.post(`/jenkins/jobs/${jobId}/build/`, params)
}

export const getBuilds = (params?: any) => {
  return request.get('/cicd/builds/', { params })
}

export const getBuildLog = (buildId: number) => {
  return request.get(`/cicd/builds/${buildId}/logs`)
}

// 兼容别名
export const getJenkinsServers = getServers
export const createJenkinsServer = createServer
export const updateJenkinsServer = updateServer
export const deleteJenkinsServer = deleteServer
export const testJenkinsConnection = testServer
