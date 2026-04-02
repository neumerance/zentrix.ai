import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('@/views/Login.vue'),
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      name: 'live-feed',
      component: () => import('@/views/LiveFeed.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/events',
      name: 'events',
      component: () => import('@/views/EventTimeline.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/events/:id',
      name: 'event-detail',
      component: () => import('@/views/EventDetail.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/alerts',
      name: 'alerts',
      component: () => import('@/views/AlertPanel.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/faces',
      name: 'faces',
      component: () => import('@/views/FaceDatabase.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/watchlist',
      name: 'watchlist',
      component: () => import('@/views/Watchlist.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/roi-editor',
      name: 'roi-editor',
      component: () => import('@/views/ROIEditor.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/system',
      name: 'system-health',
      component: () => import('@/views/SystemHealth.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/settings',
      name: 'settings',
      component: () => import('@/views/Settings.vue'),
      meta: { requiresAuth: true },
    },
  ],
})

router.beforeEach((to) => {
  const token = localStorage.getItem('auth_token')

  if (to.meta.requiresAuth !== false && !token) {
    return { name: 'login' }
  }

  if (to.name === 'login' && token) {
    return { name: 'live-feed' }
  }
})

export default router
