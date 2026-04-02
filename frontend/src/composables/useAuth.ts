import { useAuthStore } from '@/stores/auth'
import { storeToRefs } from 'pinia'

export function useAuth() {
  const store = useAuthStore()
  const { user, token, isAuthenticated, isAdmin } = storeToRefs(store)

  return {
    user,
    token,
    isAuthenticated,
    isAdmin,
    login: store.login,
    logout: store.logout,
  }
}
