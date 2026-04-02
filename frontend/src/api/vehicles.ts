import { apiClient } from './client'

export interface WatchlistPlate {
  id: number
  plate_number: string
  description: string
  alert_priority: string
  created_at: string
}

export interface VehicleEvent {
  id: number
  plate_number: string
  camera_id: number
  camera_name: string
  timestamp: string
  confidence: number
  thumbnail_url: string
}

export function getWatchlistPlates() {
  return apiClient.get<WatchlistPlate[]>('/vehicles/watchlist')
}

export function createWatchlistPlate(data: Omit<WatchlistPlate, 'id' | 'created_at'>) {
  return apiClient.post<WatchlistPlate>('/vehicles/watchlist', data)
}

export function deleteWatchlistPlate(id: number) {
  return apiClient.delete(`/vehicles/watchlist/${id}`)
}

export function getVehicleEvents(params?: Record<string, unknown>) {
  return apiClient.get<VehicleEvent[]>('/vehicles/events', { params })
}
