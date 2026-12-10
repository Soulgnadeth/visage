import { afterEach, describe, expect, it, vi } from 'vitest'
import { ApiError, http } from './http'

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

async function rejectionOf(promise: Promise<unknown>): Promise<ApiError> {
  try {
    await promise
  } catch (caught) {
    return caught as ApiError
  }
  throw new Error('expected the request to fail')
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('http client', () => {
  it('returns parsed JSON on success', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond({ match_threshold: 0.45 })),
    )

    await expect(http.get('/x')).resolves.toEqual({ match_threshold: 0.45 })
  })

  it('maps backend error codes to friendly messages', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond(
          { error: { code: 'DUPLICATE_NAME', message: 'db detail' } },
          409,
        ),
      ),
    )

    const error = await rejectionOf(http.get('/x'))

    expect(error).toBeInstanceOf(ApiError)
    expect(error.code).toBe('DUPLICATE_NAME')
    expect(error.message).toBe('ມີບຸກຄົນຊື່ນີ້ແລ້ວ.')
    expect(error.serverMessage).toBe('db detail')
  })

  it('falls back to the server message for unknown codes', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ error: { code: 'WEIRD_CODE', message: 'Odd failure' } }, 400),
      ),
    )

    const error = await rejectionOf(http.get('/x'))

    expect(error.code).toBe('WEIRD_CODE')
    expect(error.message).toBe('Odd failure')
  })

  it('returns undefined for 204 responses', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(null, 204)),
    )

    await expect(http.delete('/x')).resolves.toBeUndefined()
  })

  it('reports network failures', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => {
        throw new TypeError('boom')
      }),
    )

    await expect(http.get('/x')).rejects.toMatchObject({
      code: 'NETWORK_ERROR',
    })
  })
})
