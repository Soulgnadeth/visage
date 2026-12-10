import type {
  Category,
  Page,
  PersonCreate,
  PersonDetail,
  PersonSummary,
  PersonUpdate,
  ReferencesUploadResult,
} from '../types'
import { http } from './http'

export interface ListPersonsParams {
  query?: string
  category?: Category
  page?: number
  page_size?: number
}

export function listPersons(
  params: ListPersonsParams = {},
): Promise<Page<PersonSummary>> {
  const search = new URLSearchParams()
  if (params.query) search.set('query', params.query)
  if (params.category) search.set('category', params.category)
  if (params.page) search.set('page', String(params.page))
  if (params.page_size) search.set('page_size', String(params.page_size))
  const queryString = search.toString()
  return http.get<Page<PersonSummary>>(
    `/api/v1/persons${queryString ? `?${queryString}` : ''}`,
  )
}

export function createPerson(data: PersonCreate): Promise<PersonSummary> {
  return http.postJson<PersonSummary>('/api/v1/persons', data)
}

export function updatePerson(
  id: number,
  data: PersonUpdate,
): Promise<PersonSummary> {
  return http.patchJson<PersonSummary>(`/api/v1/persons/${id}`, data)
}

export function getPerson(id: number): Promise<PersonDetail> {
  return http.get<PersonDetail>(`/api/v1/persons/${id}`)
}

export function deleteReference(
  personId: number,
  referenceId: number,
): Promise<void> {
  return http.delete<void>(
    `/api/v1/persons/${personId}/references/${referenceId}`,
  )
}

export function deletePerson(personId: number): Promise<void> {
  return http.delete<void>(`/api/v1/persons/${personId}`)
}

export function uploadReferences(
  personId: number,
  files: File[],
): Promise<ReferencesUploadResult> {
  const form = new FormData()
  for (const file of files) {
    form.append('files', file, file.name)
  }
  return http.postForm<ReferencesUploadResult>(
    `/api/v1/persons/${personId}/references`,
    form,
  )
}
