import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiClient } from '@/api/client'

export interface Alert {
  id: number
  event_id: number
  priority: 'critical' | 'high' | 'medium' | 'low'
  message: string
  timestamp: string
  read: boolean
}

export const useAlertsStore = defineStore('alerts', () => {
  const alerts = ref<Alert[]>([])

  const unreadCount = computed(() => alerts.value.filter((a) => !a.read).length)

  async function fetchAlerts() {
    const response = await apiClient.get<Alert[]>('/alerts')
    alerts.value = response.data
  }

  async function markAsRead(alertId: number) {
    await apiClient.patch(`/alerts/${alertId}`, { read: true })
    const alert = alerts.value.find((a) => a.id === alertId)
    if (alert) {
      alert.read = true
    }
  }

  return { alerts, unreadCount, fetchAlerts, markAsRead }
})
