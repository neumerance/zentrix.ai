import { apiClient } from './client'
import type { Camera } from '@/stores/cameras'

export function getCameras() {
  return apiClient.get<Camera[]>('/cameras')
}

export function getCamera(id: number) {
  return apiClient.get<Camera>(`/cameras/${id}`)
}

export function createCamera(data: Omit<Camera, 'id'>) {
  return apiClient.post<Camera>('/cameras', data)
}

export function updateCamera(id: number, data: Partial<Camera>) {
  return apiClient.put<Camera>(`/cameras/${id}`, data)
}

export function deleteCamera(id: number) {
  return apiClient.delete(`/cameras/${id}`)
}
