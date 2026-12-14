import type {
  Analysis,
  AnalysisSummary,
  Face,
  FaceLabelUpdate,
  Page,
} from '../types'
import { http } from './http'

export interface ListAnalysesParams {
  page?: number
  page_size?: number
  query?: string
}

export function listAnalyses(
  params: ListAnalysesParams = {},
): Promise<Page<AnalysisSummary>> {
  const search = new URLSearchParams()
  if (params.page) search.set('page', String(params.page))
  if (params.page_size) search.set('page_size', String(params.page_size))
  if (params.query) search.set('query', params.query)
  const queryString = search.toString()
  return http.get<Page<AnalysisSummary>>(
    `/api/v1/analyses${queryString ? `?${queryString}` : ''}`,
  )
}

export function analyzeImage(
  file: File,
  category?: string | null,
): Promise<Analysis> {
  const form = new FormData()
  form.append('image', file, file.name)
  if (category) {
    form.append('category', category)
  }
  return http.postForm<Analysis>('/api/v1/analyses', form)
}

export function getAnalysis(id: number): Promise<Analysis> {
  return http.get<Analysis>(`/api/v1/analyses/${id}`)
}

export function deleteAnalysis(id: number): Promise<void> {
  return http.delete<void>(`/api/v1/analyses/${id}`)
}

export function labelFace(
  analysisId: number,
  faceId: number,
  update: FaceLabelUpdate,
): Promise<Face> {
  return http.putJson<Face>(
    `/api/v1/analyses/${analysisId}/faces/${faceId}/label`,
    update,
  )
}
