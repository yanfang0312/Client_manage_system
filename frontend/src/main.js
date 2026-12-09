import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'

import 'element-plus/dist/index.css'
import '@/styles/main.css'

import App from '@/App.vue'
import router from '@/router'
import { useUserStore } from '@/stores/user'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(ElementPlus, { locale: zhCn })

// 任意接口返回 401 时，清理登录态并统一跳回登录页
window.addEventListener('auth:expired', () => {
  const current = router.currentRoute.value
  useUserStore(pinia).reset()
  if (current.name === 'Login') return
  router.replace({
    name: 'Login',
    query: { expired: '1', redirect: current.fullPath },
  })
})

app.mount('#app')
