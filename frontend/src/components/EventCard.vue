<script setup lang="ts">
interface SecurityEvent {
  id: number
  event_type: string
  camera_name: string
  timestamp: string
  confidence: number
  acknowledged: boolean
}

defineProps<{
  event: SecurityEvent
}>()
</script>

<template>
  <div class="rounded-lg bg-gray-800 p-4">
    <div class="flex items-start justify-between">
      <div>
        <span class="text-sm font-semibold text-white">{{ event.event_type }}</span>
        <p class="mt-1 text-xs text-gray-400">{{ event.camera_name }}</p>
      </div>
      <span v-if="event.acknowledged" class="rounded bg-green-900 px-2 py-0.5 text-xs text-green-300">Ack</span>
    </div>
    <div class="mt-3 flex items-center justify-between text-xs text-gray-500">
      <span>{{ event.timestamp }}</span>
      <span>{{ (event.confidence * 100).toFixed(1) }}%</span>
    </div>
  </div>
</template>
