import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getCameras } from '@/api/cameras'

export interface Camera {
  id: number
  name: string
  stream_url: string
  location: string
  status: string
  resolution: string
  fps: number
}

export const useCamerasStore = defineStore('cameras', () => {
  const cameras = ref<Camera[]>([])
  const loading = ref(false)

  async function fetchCameras() {
    loading.value = true
    try {
      const response = await getCameras()
      cameras.value = response.data
    } finally {
      loading.value = false
    }
  }

  return { cameras, loading, fetchCameras }
})
