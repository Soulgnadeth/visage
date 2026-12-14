import type { PersonBrief } from './analysis'

export interface VideoPerson {
  person: PersonBrief | null
  frames_seen: number
  best_similarity: number | null
  first_seen_ms: number
  last_seen_ms: number
  crop_url: string | null
}

export interface VideoBox {
  x: number
  y: number
  w: number
  h: number
  person_id: number | null
  similarity: number | null
}

export interface VideoFrame {
  time_ms: number
  boxes: VideoBox[]
}

export interface VideoAnalysisSummary {
  id: number
  thumb_url: string | null
  original_filename: string
  duration_ms: number
  category_used: string | null
  created_at: string
}

export interface VideoAnalysis extends VideoAnalysisSummary {
  video_url: string
  width: number | null
  height: number | null
  sampled_fps: number
  frames_analyzed: number
  model_name: string
  threshold_used: number
  inference_ms: number
  people: VideoPerson[]
  frames: VideoFrame[]
}
