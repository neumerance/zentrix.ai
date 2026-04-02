import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getEvents, acknowledgeEvent as apiAcknowledgeEvent } from '@/api/events'

export interface SecurityEvent {
  id: number
  event_type: string
  camera_id: number
  camera_name: string
  timestamp: string
  confidence: number
  thumbnail_url: string
  acknowledged: boolean
  metadata: Record<string, unknown>
}

export interface EventFilters {
  event_type?: string
  camera_id?: number
  start_date?: string
  end_date?: string
  acknowledged?: boolean
  page?: number
  page_size?: number
}

export const useEventsStore = defineStore('events', () => {
  const events = ref<SecurityEvent[]>([])
  const filters = ref<EventFilters>({})
  const loading = ref(false)

  async function fetchEvents(params?: EventFilters) {
    loading.value = true
    if (params) {
      filters.value = params
    }
    try {
      const response = await getEvents(filters.value)
      events.value = response.data
    } finally {
      loading.value = false
    }
  }

  async function acknowledgeEvent(eventId: number) {
    await apiAcknowledgeEvent(eventId)
    const event = events.value.find((e) => e.id === eventId)
    if (event) {
      event.acknowledged = true
    }
  }

  return { events, filters, loading, fetchEvents, acknowledgeEvent }
})
