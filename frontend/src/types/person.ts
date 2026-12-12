// Category keys are user-maintained; the display name comes from the API.
export type Category = string

export interface Reference {
  id: number
  image_url: string
  thumb_url: string
  created_at: string
}

export interface PersonSummary {
  id: number
  name: string
  category: Category
  reference_count: number
  thumb_url: string | null
  created_at: string
}

export interface PersonDetail extends PersonSummary {
  notes: string | null
  references: Reference[]
}

export interface PersonCreate {
  name: string
  category: Category
  notes?: string | null
}

export interface PersonUpdate {
  name?: string
  category?: Category
  notes?: string | null
}

export interface AcceptedReference extends Reference {
  filename: string
}

export interface RejectedFile {
  filename: string
  code: string
  message: string
}

export interface ReferencesUploadResult {
  accepted: AcceptedReference[]
  rejected: RejectedFile[]
}
