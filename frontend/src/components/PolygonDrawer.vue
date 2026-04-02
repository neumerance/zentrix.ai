<script setup lang="ts">
defineProps<{
  polygon: number[][]
}>()
</script>

<template>
  <div class="relative aspect-video w-full overflow-hidden rounded-lg border border-gray-700 bg-gray-900">
    <canvas class="h-full w-full" />
    <p v-if="!polygon.length" class="absolute inset-0 flex items-center justify-center text-sm text-gray-500">
      Click to draw polygon points
    </p>
  </div>
</template>
