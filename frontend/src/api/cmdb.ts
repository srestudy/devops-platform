import request from '@/utils/request'

// 应用
export const getApps = (params?: any) => request.get('/cmdb/apps/', { params })
export const createApp = (data: any) => request.post('/cmdb/apps/', data)
export const updateApp = (id: number, data: any) => request.put(`/cmdb/apps/${id}/`, data)
export const deleteApp = (id: number) => request.delete(`/cmdb/apps/${id}/`)

// 环境
export const getEnvironments = (params?: any) => request.get('/cmdb/environments/', { params })
export const getEnvs = getEnvironments
export const createEnvironment = (data: any) => request.post('/cmdb/environments/', data)
export const createEnv = createEnvironment
export const updateEnvironment = (id: number, data: any) => request.put(`/cmdb/environments/${id}/`, data)
export const updateEnv = updateEnvironment
export const deleteEnvironment = (id: number) => request.delete(`/cmdb/environments/${id}/`)
export const deleteEnv = deleteEnvironment

// 主机
export const getHosts = (params?: any) => request.get('/cmdb/hosts/', { params })
export const createHost = (data: any) => request.post('/cmdb/hosts/', data)
export const updateHost = (id: number, data: any) => request.put(`/cmdb/hosts/${id}/`, data)
export const deleteHost = (id: number) => request.delete(`/cmdb/hosts/${id}/`)

// 产品
export const getProducts = (params?: any) => request.get('/cmdb/products/', { params })
export const createProduct = (data: any) => request.post('/cmdb/products/', data)
export const updateProduct = (id: number, data: any) => request.put(`/cmdb/products/${id}/`, data)
export const deleteProduct = (id: number) => request.delete(`/cmdb/products/${id}/`)

// 业务线
export const getBusinessLines = (params?: any) => request.get('/cmdb/business-lines/', { params })
export const createBusinessLine = (data: any) => request.post('/cmdb/business-lines/', data)
export const updateBusinessLine = (id: number, data: any) => request.put(`/cmdb/business-lines/${id}/`, data)
export const deleteBusinessLine = (id: number) => request.delete(`/cmdb/business-lines/${id}/`)

// 应用主机关联
export const getAppHostMappings = (params?: any) => request.get('/cmdb/app-host-mappings/', { params })
export const createAppHostMapping = (data: any) => request.post('/cmdb/app-host-mappings/', data)
export const updateAppHostMapping = (id: number, data: any) => request.put(`/cmdb/app-host-mappings/${id}/`, data)
export const deleteAppHostMapping = (id: number) => request.delete(`/cmdb/app-host-mappings/${id}/`)

// 应用配置变量
export const getAppConfigs = (params?: any) => request.get('/cmdb/app-configs/', { params })
export const createAppConfig = (data: any) => request.post('/cmdb/app-configs/', data)
export const updateAppConfig = (id: number, data: any) => request.put(`/cmdb/app-configs/${id}/`, data)
export const deleteAppConfig = (id: number) => request.delete(`/cmdb/app-configs/${id}/`)
export const batchCreateAppConfig = (data: any) => request.post('/cmdb/app-configs/batch_create/', data)

// SSH连接测试
export const testHostSSH = (id: number) => request.post(`/cmdb/hosts/${id}/ssh_test/`)
export const batchTestHostSSH = (data: any) => request.post('/cmdb/hosts/batch_ssh_test/', data)

// 应用仪表盘
export const getAppDashboard = (id: number) => request.get(`/cmdb/apps/${id}/dashboard/`)

// 应用依赖拓扑
export const getAppDependencies = (params?: any) => request.get('/cmdb/app-dependencies/', { params })
export const createAppDependency = (data: any) => request.post('/cmdb/app-dependencies/', data)
export const updateAppDependency = (id: number, data: any) => request.put(`/cmdb/app-dependencies/${id}/`, data)
export const deleteAppDependency = (id: number) => request.delete(`/cmdb/app-dependencies/${id}/`)
export const getAppTopology = () => request.get('/cmdb/apps/topology/')

// 主机批量导入
export const batchImportHosts = (data: any) => request.post('/cmdb/hosts/batch_import/', data)
