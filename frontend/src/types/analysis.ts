import type { Category } from './person'

export type LabelStatus =
  | 'auto_matched'
  | 'auto_unknown'
  | 'manual_assigned'
  | 'manual_unknown'

export interface Bbox {
  x: number
  y: number
  w: number
  h: number
}

export interface PersonBrief {
  id: number
  name: string
  category: Category
}

export interface Face {
  id: number
  bbox: Bbox
  det_score: number
  person: PersonBrief | null
  similarity: number | null
  label_status: LabelStatus
}

export interface AnalysisSummary {
  id: number
  image_url: string
  thumb_url: string | null
  original_filename: string
  face_count: number
  category_used: string | null
  created_at: string
}

export interface Analysis extends AnalysisSummary {
  width: number
  height: number
  faces_skipped: number
  model_name: string
  threshold_used: number
  inference_ms: number
  faces: Face[]
}

export interface FaceLabelUpdate {
  person_id?: number | null
  new_person?: { name: string; category: Category }
  add_as_reference?: boolean
}
