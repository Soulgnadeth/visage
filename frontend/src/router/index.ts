import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import AboutView from '../views/AboutView.vue'
import AnalysisDetailView from '../views/AnalysisDetailView.vue'
import AnalyzeListView from '../views/AnalyzeListView.vue'
import AnalyzeNewView from '../views/AnalyzeNewView.vue'
import CameraDetailView from '../views/CameraDetailView.vue'
import CameraListView from '../views/CameraListView.vue'
import CameraNewView from '../views/CameraNewView.vue'
import HomeView from '../views/HomeView.vue'
import PersonDetailView from '../views/PersonDetailView.vue'
import PersonsView from '../views/PersonsView.vue'
import SettingsView from '../views/SettingsView.vue'
import VideoDetailView from '../views/VideoDetailView.vue'
import VideoListView from '../views/VideoListView.vue'
import VideoNewView from '../views/VideoNewView.vue'

export const routes: RouteRecordRaw[] = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/about', name: 'about', component: AboutView },
  { path: '/analyze', name: 'analyze', component: AnalyzeListView },
  {
    path: '/analyze/new',
    name: 'analyze-new',
    component: AnalyzeNewView,
  },
  { path: '/video', name: 'video', component: VideoListView },
  {
    path: '/video/new',
    name: 'video-new',
    component: VideoNewView,
  },
  {
    path: '/video/:id',
    name: 'video-detail',
    component: VideoDetailView,
  },
  { path: '/camera', name: 'camera', component: CameraListView },
  {
    path: '/camera/new',
    name: 'camera-new',
    component: CameraNewView,
  },
  {
    path: '/camera/sessions/:id',
    name: 'camera-detail',
    component: CameraDetailView,
  },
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
