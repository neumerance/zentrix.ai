<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useToast } from 'primevue/usetoast'
import InputText from 'primevue/inputtext'
import Password from 'primevue/password'
import Button from 'primevue/button'

const authStore = useAuthStore()
const toast = useToast()

const username = ref('')
const password = ref('')
const loading = ref(false)

async function handleLogin() {
  if (!username.value || !password.value) {
    toast.add({ severity: 'warn', summary: 'Validation', detail: 'Please fill in all fields', life: 3000 })
    return
  }

  loading.value = true
  try {
    await authStore.login(username.value, password.value)
  } catch {
    toast.add({ severity: 'error', summary: 'Login Failed', detail: 'Invalid credentials', life: 3000 })
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="flex min-h-screen items-center justify-center bg-gray-950">
    <div class="w-full max-w-md rounded-2xl bg-gray-900 p-8 shadow-xl">
      <div class="mb-8 text-center">
        <h1 class="text-3xl font-bold text-white">Zentrix AI</h1>
        <p class="mt-2 text-gray-400">CCTV Monitoring System</p>
      </div>

      <form @submit.prevent="handleLogin" class="space-y-6">
        <div class="flex flex-col gap-2">
          <label for="username" class="text-sm font-medium text-gray-300">Username</label>
          <InputText id="username" v-model="username" placeholder="Enter username" class="w-full" />
        </div>

        <div class="flex flex-col gap-2">
          <label for="password" class="text-sm font-medium text-gray-300">Password</label>
          <Password id="password" v-model="password" placeholder="Enter password" :feedback="false" toggle-mask class="w-full" input-class="w-full" />
        </div>

        <Button type="submit" label="Sign In" icon="pi pi-sign-in" :loading="loading" class="w-full" />
      </form>
    </div>
  </div>
</template>
