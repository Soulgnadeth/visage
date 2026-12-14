import type { Page, VideoAnalysis, VideoAnalysisSummary } from '../types'
import { http } from './http'

export interface ListVideosParams {
  page?: number
  page_size?: number
  query?: string
}

export function analyzeVideo(
  file: File,
  category?: string | null,
): Promise<VideoAnalysis> {
  const form = new FormData()
  form.append('video', file, file.name)
  if (category) {
    form.append('category', category)
  }
  return http.postForm<VideoAnalysis>('/api/v1/video-analyses', form)
}

export function listVideoAnalyses(
  params: ListVideosParams = {},
): Promise<Page<VideoAnalysisSummary>> {
  const search = new URLSearchParams()
  if (params.page) search.set('page', String(params.page))
  if (params.page_size) search.set('page_size', String(params.page_size))
  if (params.query) search.set('query', params.query)
  const queryString = search.toString()
  return http.get<Page<VideoAnalysisSummary>>(
    `/api/v1/video-analyses${queryString ? `?${queryString}` : ''}`,
  )
}

export function getVideoAnalysis(id: number): Promise<VideoAnalysis> {
  return http.get<VideoAnalysis>(`/api/v1/video-analyses/${id}`)
}

export function deleteVideoAnalysis(id: number): Promise<void> {
  return http.delete<void>(`/api/v1/video-analyses/${id}`)
}
