import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import AnalysisDetailView from '../views/AnalysisDetailView.vue'
import AnalyzeView from '../views/AnalyzeView.vue'
import HistoryView from '../views/HistoryView.vue'
import PersonDetailView from '../views/PersonDetailView.vue'
import PersonsView from '../views/PersonsView.vue'
import SettingsView from '../views/SettingsView.vue'

export const routes: RouteRecordRaw[] = [
  { path: '/', redirect: '/analyze' },
  { path: '/analyze', name: 'analyze', component: AnalyzeView },
  { path: '/people', name: 'people', component: PersonsView },
  {
    path: '/people/:id',
    name: 'person-detail',
    component: PersonDetailView,
  },
  { path: '/history', name: 'history', component: HistoryView },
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
