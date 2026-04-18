import axios from 'axios'
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const api = axios.create({ baseURL: BASE_URL, timeout: 120000 })

export async function detectPlate(imageFile) {
  const fd = new FormData(); fd.append('file', imageFile)
  return (await api.post('/api/detect', fd, { headers: { 'Content-Type': 'multipart/form-data' } })).data
}
export async function uploadVideo(videoFile, frameSkip = 5, onProgress) {
  const fd = new FormData(); fd.append('file', videoFile)
  return (await api.post(`/api/upload-video?frame_skip=${frameSkip}`, fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => { if (onProgress && e.total) onProgress(Math.round((e.loaded*100)/e.total)) }
  })).data
}
export async function getHistory({ limit=50, offset=0, plate='', state='' } = {}) {
  const params = { limit, offset }
  if (plate) params.plate = plate; if (state) params.state = state
  return (await api.get('/api/history', { params })).data
}
export async function getStats() { return (await api.get('/api/history/stats')).data }
export async function deleteDetection(id) { return (await api.delete(`/api/history/${id}`)).data }
export default api
