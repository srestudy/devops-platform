import request from '@/utils/request'

// 模板管理
export const getTemplates = (params?: any) => {
  return request.get('/repository/templates/', { params })
}

export const createTemplate = (data: any) => {
  return request.post('/repository/templates/', data)
}

export const updateTemplate = (id: number, data: any) => {
  return request.put(`/repository/templates/${id}/`, data)
}

export const deleteTemplate = (id: number) => {
  return request.delete(`/repository/templates/${id}/`)
}

export const renderTemplate = (id: number, data?: any) => {
  return request.post(`/repository/templates/${id}/render/`, data)
}

// 脚本管理
export const getScripts = (params?: any) => {
  return request.get('/repository/scripts/', { params })
}

export const createScript = (data: any) => {
  return request.post('/repository/scripts/', data)
}

export const updateScript = (id: number, data: any) => {
  return request.put(`/repository/scripts/${id}/`, data)
}

export const deleteScript = (id: number) => {
  return request.delete(`/repository/scripts/${id}/`)
}
