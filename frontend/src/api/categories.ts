import type { CategoryRecord } from '../types'
import { http } from './http'

export function listCategories(): Promise<{ items: CategoryRecord[] }> {
  return http.get<{ items: CategoryRecord[] }>('/api/v1/categories')
}

export function createCategory(name: string): Promise<CategoryRecord> {
  return http.postJson<CategoryRecord>('/api/v1/categories', { name })
}

export function renameCategory(
  id: number,
  name: string,
): Promise<CategoryRecord> {
  return http.patchJson<CategoryRecord>(`/api/v1/categories/${id}`, {
    name,
  })
}

export function deleteCategory(id: number): Promise<void> {
  return http.delete<void>(`/api/v1/categories/${id}`)
}
