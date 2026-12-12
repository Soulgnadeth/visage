import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import AboutView from '../views/AboutView.vue'
import AnalysisDetailView from '../views/AnalysisDetailView.vue'
import AnalyzeView from '../views/AnalyzeView.vue'
import CameraView from '../views/CameraView.vue'
import HomeView from '../views/HomeView.vue'
import PersonDetailView from '../views/PersonDetailView.vue'
import PersonsView from '../views/PersonsView.vue'
import SettingsView from '../views/SettingsView.vue'
import VideoView from '../views/VideoView.vue'

export const routes: RouteRecordRaw[] = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/about', name: 'about', component: AboutView },
  { path: '/analyze', name: 'analyze', component: AnalyzeView },
  { path: '/video', name: 'video', component: VideoView },
  { path: '/camera', name: 'camera', component: CameraView },
  { path: '/people', name: 'people', component: PersonsView },
  {
    path: '/people/:id',
    name: 'person-detail',
    component: PersonDetailView,
  },
  {
    path: '/analyses/:id',
    name: 'analysis-detail',
    component: AnalysisDetailView,
  },
  { path: '/settings', name: 'settings', component: SettingsView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
