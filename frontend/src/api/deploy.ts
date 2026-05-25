import request from '@/utils/request'

export const getReleases = (params?: any) => request.get('/deploy/releases/', { params })
export const createRelease = (data: any) => request.post('/deploy/releases/', data)
export const updateRelease = (id: number, data: any) => request.put(`/deploy/releases/${id}/`, data)
export const deleteRelease = (id: number) => request.delete(`/deploy/releases/${id}/`)
export const submitRelease = (id: number) => request.post(`/deploy/releases/${id}/submit/`)
export const approveRelease = (id: number, data: any) => request.post(`/deploy/releases/${id}/approve/`, data)
export const deployRelease = (id: number) => request.post(`/deploy/releases/${id}/deploy/`)
export const rollbackRelease = (id: number) => request.post(`/deploy/releases/${id}/rollback/`)
