<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  priority: string
}>()

const badgeClass = computed(() => {
  const classes: Record<string, string> = {
    critical: 'bg-red-600 text-white',
    high: 'bg-orange-500 text-white',
    medium: 'bg-yellow-500 text-black',
    low: 'bg-blue-500 text-white',
  }
  return classes[props.priority] ?? 'bg-gray-500 text-white'
})
</script>

<template>
  <span :class="badgeClass" class="inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium uppercase">
    {{ priority }}
  </span>
</template>
