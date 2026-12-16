import type {
  CameraConfig,
  CameraConfigInput,
  CameraFrameResult,
  CameraSession,
  CameraSessionSummary,
  CameraSource,
  Page,
  PtzCommand,
} from '../types'
import { http } from './http'

export const CAMERA_STREAM_URL = '/api/v1/camera/stream'

export function startCameraSession(
  name?: string,
  category?: string | null,
  source: CameraSource = 'reolink',
): Promise<CameraSession> {
  return http.postJson<CameraSession>('/api/v1/camera/sessions', {
    name: name?.trim() || null,
    category: category || null,
    source,
  })
}

export function listCameraSessions(
  page = 1,
  pageSize = 50,
  query?: string,
): Promise<Page<CameraSessionSummary>> {
  const search = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  })
  if (query) {
    search.set('query', query)
  }
  return http.get<Page<CameraSessionSummary>>(
    `/api/v1/camera/sessions?${search.toString()}`,
  )
}

export function continueCameraSession(
  id: number,
): Promise<CameraSession> {
  return http.postJson<CameraSession>(
    `/api/v1/camera/sessions/${id}/continue`,
    {},
  )
}

export function cameraExportUrl(id: number): string {
  return `/api/v1/camera/sessions/${id}/export.csv`
}

export function deleteCameraSession(id: number): Promise<void> {
  return http.delete<void>(`/api/v1/camera/sessions/${id}`)
}

export function getCameraConfig(): Promise<CameraConfig> {
  return http.get<CameraConfig>('/api/v1/camera/config')
}

export function saveCameraConfig(
  input: CameraConfigInput,
): Promise<CameraConfig> {
  return http.putJson<CameraConfig>('/api/v1/camera/config', input)
}

export function stopCameraSession(id: number): Promise<CameraSession> {
  return http.postJson<CameraSession>(
    `/api/v1/camera/sessions/${id}/stop`,
    {},
  )
}

export function getCameraSession(id: number): Promise<CameraSession> {
  return http.get<CameraSession>(`/api/v1/camera/sessions/${id}`)
}

export function getCameraStatus(): Promise<CameraSession | null> {
  return http.get<CameraSession | null>('/api/v1/camera/status')
}

export function sendPtz(command: PtzCommand): Promise<void> {
  return http.postJson<void>('/api/v1/camera/ptz', command)
}

export function uploadBrowserFrame(
  sessionId: number,
  frame: Blob,
): Promise<CameraFrameResult> {
  const form = new FormData()
  form.append('frame', frame, 'frame.jpg')
  return http.postForm<CameraFrameResult>(
    `/api/v1/camera/sessions/${sessionId}/frame`,
    form,
  )
}
