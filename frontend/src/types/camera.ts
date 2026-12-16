export type CameraSource = 'reolink' | 'webcam' | 'browser'
export type PtzDirection = 'left' | 'right' | 'up' | 'down'
export type PtzAction = 'start' | 'stop'

export interface CameraPerson {
  person_id: number | null
  name: string | null
  first_seen: string
  last_seen: string
  sightings: number
  best_similarity: number | null
  crop_url: string | null
  frame_url: string | null
}

export interface CameraSession {
  id: number
  name: string
  source: CameraSource
  category_used: string | null
  status: 'active' | 'stopped'
  started_at: string
  ended_at: string | null
  connected: boolean
  people: CameraPerson[]
  unknown_current: number
  unknown_sightings: number
}

export interface CameraSessionSummary {
  id: number
  name: string
  source: CameraSource
  category_used: string | null
  status: 'active' | 'stopped'
  started_at: string
  ended_at: string | null
  people_count: number
}

export interface CameraFrameBox {
  x: number
  y: number
  w: number
  h: number
  label: string
  known: boolean
}

export interface CameraFrameResult {
  width: number
  height: number
  boxes: CameraFrameBox[]
}

export interface PtzCommand {
  direction: PtzDirection
  action: PtzAction
  speed?: number
}

export interface CameraConfig {
  ip: string
  user: string
  password_set: boolean
}

export interface CameraConfigInput {
  ip: string
  user: string
  password?: string | null
}
