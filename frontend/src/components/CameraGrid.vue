<script setup lang="ts">
interface Camera {
  id: number
  name: string
  stream_url: string
  location: string
  status: string
}

defineProps<{
  cameras: Camera[]
}>()
</script>

<template>
  <div class="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
    <div v-for="camera in cameras" :key="camera.id" class="overflow-hidden rounded-lg bg-gray-800">
      <div class="aspect-video bg-gray-900 flex items-center justify-center">
        <span class="text-gray-500">{{ camera.name }}</span>
      </div>
      <div class="p-3">
        <p class="text-sm font-medium text-white">{{ camera.name }}</p>
        <p class="text-xs text-gray-400">{{ camera.location }}</p>
      </div>
    </div>
  </div>
</template>
