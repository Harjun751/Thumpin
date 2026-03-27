import { createRouter, createWebHistory } from 'vue-router'
import WelcomePage from '@/pages/WelcomePage.vue'
import MusicRoom from '@/pages/MusicRoom.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'welcome',
      component: WelcomePage,
    },
    {
      path: '/room/:id',
      name: 'room',
      component: MusicRoom,
      props: true,
    },
  ],
})

export default router
