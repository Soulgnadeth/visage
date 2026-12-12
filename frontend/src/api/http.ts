// Fetch wrapper: parses the backend error shape and maps codes to messages.
// Error responses look like { error: { code, message, details? } }.

import type { ErrorBody } from '../types/error'

export const ERROR_MESSAGES: Record<string, string> = {
  BAD_REQUEST: 'ຄຳຮ້ອງຂໍບໍ່ຖືກຕ້ອງ.',
  NOT_FOUND: 'ບໍ່ພົບລາຍການທີ່ຮ້ອງຂໍ.',
  DUPLICATE_NAME: 'ມີບຸກຄົນຊື່ນີ້ແລ້ວ.',
  FILE_TOO_LARGE: 'ໄຟລ໌ໃຫຍ່ເກີນຂີດຈຳກັດ.',
  UNSUPPORTED_MEDIA: 'ໄຟລ໌ນີ້ບໍ່ຮອງຮັບ ຫຼື ເສຍຫາຍ.',
  VIDEO_TOO_LONG: 'ວິດີໂອຍາວເກີນຂີດຈຳກັດ 30 ວິນາທີ.',
  VALIDATION_ERROR: 'ຄ່າບາງຢ່າງບໍ່ຖືກຕ້ອງ.',
  NO_FACE: 'ບໍ່ພົບໜ້າໃນຮູບ.',
  MULTIPLE_FACES: 'ຮູບມີຫຼາຍກວ່າໜຶ່ງໜ້າ.',
  IMAGE_TOO_LARGE_PIXELS: 'ຂະໜາດຮູບໃຫຍ່ເກີນໄປ.',
  MODEL_NOT_READY: 'ໂມເດລກຳລັງໂຫຼດ. ລອງໃໝ່ອີກຄັ້ງ.',
  CAMERA_UNAVAILABLE: 'ບໍ່ສາມາດເຊື່ອມຕໍ່ກັບກ້ອງໄດ້.',
  SESSION_ACTIVE: 'ມີ session ກ້ອງກຳລັງເຮັດວຽກຢູ່ແລ້ວ.',
  DUPLICATE_CATEGORY: 'ມີໝວດຊື່ນີ້ແລ້ວ.',
  CATEGORY_IN_USE: 'ໝວດນີ້ຍັງມີຄົນໃຊ້ຢູ່; ຍ້າຍຄົນອອກກ່ອນ.',
  INTERNAL_ERROR: 'ເກີດຂໍ້ຜິດພາດຢູ່ເຊີບເວີ.',
  HTTP_ERROR: 'ຄຳຮ້ອງຂໍລົ້ມເຫຼວ.',
  NETWORK_ERROR: 'ບໍ່ສາມາດເຊື່ອມຕໍ່ເຊີບເວີໄດ້.',
}

export class ApiError extends Error {
  readonly code: string
  readonly serverMessage?: string

  constructor(code: string, serverMessage?: string) {
    super(ERROR_MESSAGES[code] ?? serverMessage ?? ERROR_MESSAGES.HTTP_ERROR)
    this.name = 'ApiError'
    this.code = code
    this.serverMessage = serverMessage
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(path, init)
  } catch {
    throw new ApiError('NETWORK_ERROR')
  }
  if (response.status === 204) {
    return undefined as T
  }
  const body = (await response.json().catch(() => null)) as
    | (T & ErrorBody)
    | null
  if (!response.ok) {
    const error = body?.error
    throw new ApiError(error?.code ?? 'HTTP_ERROR', error?.message)
  }
  return body as T
}

export const http = {
  get<T>(path: string): Promise<T> {
    return request<T>(path)
  },
  postJson<T>(path: string, data: unknown): Promise<T> {
    return request<T>(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
  },
  putJson<T>(path: string, data: unknown): Promise<T> {
    return request<T>(path, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
  },
  patchJson<T>(path: string, data: unknown): Promise<T> {
    return request<T>(path, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    })
  },
  postForm<T>(path: string, form: FormData): Promise<T> {
    return request<T>(path, { method: 'POST', body: form })
  },
  delete<T = void>(path: string): Promise<T> {
    return request<T>(path, { method: 'DELETE' })
  },
}
