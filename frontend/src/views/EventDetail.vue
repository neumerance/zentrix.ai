<script setup lang="ts">
import { useRoute } from 'vue-router'

const route = useRoute()
const eventId = route.params.id as string
</script>

<template>
  <div class="p-6">
    <h1 class="text-2xl font-bold text-white">Event Detail</h1>
    <p class="mt-2 text-gray-400">Viewing event #{{ eventId }}</p>
  </div>
</template>
