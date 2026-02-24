import request from './request'

export const login = (data) => {
  return request.post('/auth/login', data)
}

export const getMe = () => {
  return request.get('/auth/me')
}

export const getSubjects = () => {
  return request.get('/subjects')
}

export const getMistakes = (params) => {
  return request.get('/mistakes', { params })
}

export const getMistakeDetail = (id) => {
  return request.get(`/mistakes/${id}`)
}

export const createMistake = (formData) => {
  return request.post('/mistakes', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const updateMistake = (id, data) => {
  return request.put(`/mistakes/${id}`, data)
}

export const deleteMistake = (id) => {
  return request.delete(`/mistakes/${id}`)
}

export const updateMistakeStatus = (id, status) => {
  return request.put(`/mistakes/${id}/status`, null, { params: { status } })
}

export const redoMistake = (id, formData) => {
  return request.post(`/mistakes/${id}/redo`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const getRedoHistory = (id) => {
  return request.get(`/mistakes/${id}/redo-history`)
}

export const generatePractice = (id) => {
  return request.post(`/mistakes/${id}/generate-practice`)
}

export const submitPracticeAnswer = (id, formData) => {
  return request.post(`/practice/${id}/submit`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const getWeakPoints = (subjectId) => {
  return request.get('/weak-points', { params: { subject_id: subjectId } })
}

export const getWeakPointMistakes = (id) => {
  return request.get(`/weak-points/${id}/mistakes`)
}

export const generateWeakPointPractice = (id) => {
  return request.post(`/weak-points/${id}/generate-practice`)
}

export const getOverviewStatistics = () => {
  return request.get('/statistics/overview')
}

export const getStatisticsBySubject = () => {
  return request.get('/statistics/by-subject')
}

export const getStatisticsByKnowledgePoint = (subjectId) => {
  return request.get('/statistics/by-knowledge-point', { params: { subject_id: subjectId } })
}

export const getApiKeys = () => {
  return request.get('/auth/api-keys')
}

export const createApiKey = (name) => {
  return request.post('/auth/api-keys', null, { params: { name } })
}

export const revokeApiKey = (id) => {
  return request.delete(`/auth/api-keys/${id}`)
}

export const reanalyzeMistake = (id) => {
  return request.post(`/mistakes/${id}/reanalyze`)
}
