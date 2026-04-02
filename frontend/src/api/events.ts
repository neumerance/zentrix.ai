import { apiClient } from './client'
import type { SecurityEvent, EventFilters } from '@/stores/events'

export function getEvents(params?: EventFilters) {
  return apiClient.get<SecurityEvent[]>('/events', { params })
}

export function getEvent(id: number) {
  return apiClient.get<SecurityEvent>(`/events/${id}`)
}

export function acknowledgeEvent(id: number) {
  return apiClient.patch(`/events/${id}/acknowledge`)
}
