import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue')
      },
      {
        path: 'mistakes',
        name: 'MistakeList',
        component: () => import('@/views/MistakeList.vue')
      },
      {
        path: 'mistakes/add',
        name: 'MistakeAdd',
        component: () => import('@/views/MistakeAdd.vue')
      },
      {
        path: 'mistakes/:id',
        name: 'MistakeDetail',
        component: () => import('@/views/MistakeDetail.vue')
      },
      {
        path: 'weak-points',
        name: 'WeakPoints',
        component: () => import('@/views/WeakPoints.vue')
      },
      {
        path: 'statistics',
        name: 'Statistics',
        component: () => import('@/views/Statistics.vue')
      },
      {
        path: 'api-keys',
        name: 'ApiKeys',
        component: () => import('@/views/ApiKeys.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  if (to.path !== '/login' && !userStore.token) {
    next('/login')
  } else if (to.path === '/login' && userStore.token) {
    next('/')
  } else {
    next()
  }
})

export default router
