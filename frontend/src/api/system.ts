import request from '@/utils/request'

export const login = (data: { username: string; password: string }) => {
  return request.post('/system/login/', data)
}

export const getProfile = () => {
  return request.get('/system/users/profile/')
}

export const getMenuTree = () => {
  return request.get('/system/permissions/menu_tree/')
}

export const getUsers = (params?: any) => {
  return request.get('/system/users/', { params })
}

export const createUser = (data: any) => {
  return request.post('/system/users/', data)
}

export const updateUser = (id: number, data: any) => {
  return request.put(`/system/users/${id}/`, data)
}

export const deleteUser = (id: number) => {
  return request.delete(`/system/users/${id}/`)
}

export const getRoles = (params?: any) => {
  return request.get('/system/roles/', { params })
}

export const createRole = (data: any) => {
  return request.post('/system/roles/', data)
}

export const updateRole = (id: number, data: any) => {
  return request.put(`/system/roles/${id}/`, data)
}

export const deleteRole = (id: number) => {
  return request.delete(`/system/roles/${id}/`)
}

export const getPermissions = (params?: any) => {
  return request.get('/system/permissions/', { params })
}

export const getPermissionTree = () => {
  return request.get('/system/permissions/tree/')
}

export const createPermission = (data: any) => {
  return request.post('/system/permissions/', data)
}

export const updatePermission = (id: number, data: any) => {
  return request.put(`/system/permissions/${id}/`, data)
}

export const deletePermission = (id: number) => {
  return request.delete(`/system/permissions/${id}/`)
}

export const getDepts = (params?: any) => {
  return request.get('/system/depts/', { params })
}

export const getDeptTree = () => {
  return request.get('/system/depts/tree/')
}

export const createDept = (data: any) => {
  return request.post('/system/depts/', data)
}

export const updateDept = (id: number, data: any) => {
  return request.put(`/system/depts/${id}/`, data)
}

export const deleteDept = (id: number) => {
  return request.delete(`/system/depts/${id}/`)
}

export const getIPWhitelist = (params?: any) => {
  return request.get('/system/ip-whitelist/', { params })
}

export const createIPWhitelist = (data: any) => {
  return request.post('/system/ip-whitelist/', data)
}

export const updateIPWhitelist = (id: number, data: any) => {
  return request.put(`/system/ip-whitelist/${id}/`, data)
}

export const deleteIPWhitelist = (id: number) => {
  return request.delete(`/system/ip-whitelist/${id}/`)
}

export const changePassword = (data: any) => {
  return request.put('/system/users/change_password/', data)
}
