import { createRouter, createWebHistory } from 'vue-router'

import { useUserStore } from '@/stores/user'

const MainLayout = () => import('@/layouts/MainLayout.vue')

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: MainLayout,
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/DashboardView.vue'),
        meta: { title: '工作台', icon: 'Odometer' },
      },
      {
        path: 'clients',
        name: 'Clients',
        component: () => import('@/views/client/ClientListView.vue'),
        meta: { title: '客户管理', icon: 'User' },
      },
      {
        path: 'clients/:id/edit',
        name: 'ClientEdit',
        component: () => import('@/views/client/ClientEditView.vue'),
        meta: { title: '修改客户', activeMenu: '/clients' },
      },
      {
        path: 'clients/:id/holdings',
        name: 'ClientHoldings',
        component: () => import('@/views/client/ClientHoldingsView.vue'),
        meta: { title: '客户持仓', activeMenu: '/clients' },
      },
      {
        path: 'products',
        name: 'Products',
        component: () => import('@/views/product/ProductListView.vue'),
        meta: { title: '产品管理', icon: 'Wallet' },
      },
      {
        path: 'managers',
        name: 'Managers',
        component: () => import('@/views/manager/ManagerListView.vue'),
        meta: { title: '客户经理', icon: 'Avatar' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFoundView.vue'),
    meta: { title: '页面不存在', public: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

// 登录守卫：设置标题、校验登录状态，并按需补加载用户信息
router.beforeEach(async (to) => {
  const baseTitle = '恒信银行客户管理系统'
  document.title = to.meta.title ? `${to.meta.title} · ${baseTitle}` : baseTitle

  const userStore = useUserStore()

  if (to.meta.public) {
    if (to.name === 'Login' && userStore.isLoggedIn) {
      return { name: 'Dashboard' }
    }
    return true
  }

  if (!userStore.isLoggedIn) {
    return {
      name: 'Login',
      query: to.fullPath === '/' ? {} : { redirect: to.fullPath },
    }
  }

  if (!userStore.user) {
    try {
      await userStore.loadProfile()
    } catch {
      userStore.reset()
      return {
        name: 'Login',
        query: { expired: '1', redirect: to.fullPath },
      }
    }
  }

  return true
})

export default router
