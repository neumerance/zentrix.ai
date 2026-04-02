import { apiClient } from './client'

export interface FaceProfile {
  id: number
  name: string
  label: string
  image_url: string
  created_at: string
}

export function getFaceProfiles() {
  return apiClient.get<FaceProfile[]>('/faces')
}

export function getFaceProfile(id: number) {
  return apiClient.get<FaceProfile>(`/faces/${id}`)
}

export function createFaceProfile(data: FormData) {
  return apiClient.post<FaceProfile>('/faces', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function deleteFaceProfile(id: number) {
  return apiClient.delete(`/faces/${id}`)
}
