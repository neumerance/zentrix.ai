<script setup lang="ts">
defineProps<{
  streamUrl: string
}>()
</script>

<template>
  <div class="aspect-video w-full overflow-hidden rounded-lg bg-black">
    <video class="h-full w-full" autoplay muted>
      <source :src="streamUrl" />
    </video>
  </div>
</template>
