import type { Settings } from '../types/settings'
import { http } from './http'

export function getSettings(): Promise<Settings> {
  return http.get<Settings>('/api/v1/settings')
}

export function updateSettings(matchThreshold: number): Promise<Settings> {
  return http.putJson<Settings>('/api/v1/settings', {
    match_threshold: matchThreshold,
  })
}
