import { mkdir, writeFile } from 'node:fs/promises'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { chromium } from '@playwright/test'

const here = dirname(fileURLToPath(import.meta.url))
const resultFile = resolve(
  here,
  '../../eval/results/t087_keyboard_check.json',
)
const session = {
  id: 1,
  name: 'T-087 keyboard',
  status: 'active',
  started_at: '2026-12-12T10:00:00',
  ended_at: null,
  connected: true,
  people: [],
  unknown_current: 0,
  unknown_sightings: 0,
}
const pixel = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Y9Zl1sAAAAASUVORK5CYII=',
  'base64',
)

let ptzStarts = 0
let ptzStops = 0
const browser = await chromium.launch()
const page = await browser.newPage()

await page.route('**/api/v1/camera/**', async (route) => {
  const request = route.request()
  const url = new URL(request.url())
  const path = url.pathname
  const method = request.method()
  if (path === '/api/v1/camera/config') {
    return route.fulfill({
      json: { ip: '10.0.0.5', user: 'admin', password_set: true },
    })
  }
  if (path === '/api/v1/camera/status') {
    return route.fulfill({ json: null })
  }
  if (path === '/api/v1/camera/sessions' && method === 'POST') {
    return route.fulfill({ status: 201, json: session })
  }
  if (path === '/api/v1/camera/sessions') {
    return route.fulfill({
      json: { items: [], total: 0, page: 1, page_size: 50 },
    })
  }
  if (path === '/api/v1/camera/sessions/1/stop' && method === 'POST') {
    return route.fulfill({
      json: {
        ...session,
        status: 'stopped',
        ended_at: '2026-12-12T10:05:00',
      },
    })
  }
  if (path === '/api/v1/camera/sessions/1') {
    return route.fulfill({ json: session })
  }
  if (path === '/api/v1/camera/ptz' && method === 'POST') {
    const body = request.postDataJSON()
    if (body.action === 'start') {
      ptzStarts += 1
    }
    if (body.action === 'stop') {
      ptzStops += 1
    }
    return route.fulfill({ status: 204, body: '' })
  }
  if (path === '/api/v1/camera/stream') {
    return route.fulfill({
      status: 200,
      contentType: 'image/png',
      body: pixel,
    })
  }
  return route.fulfill({ status: 404, json: {} })
})

await page.goto('http://localhost:5173/camera')
await page.waitForSelector('button.start:not([disabled])', {
  timeout: 15000,
})
await page.click('button.start')
await page.waitForSelector('img.live-video', { timeout: 15000 })

await page.keyboard.down('ArrowRight')
await page.waitForSelector('button[data-dir="right"].active', {
  timeout: 5000,
})
const activeDown = true
await page.keyboard.up('ArrowRight')
await page.waitForSelector('button[data-dir="right"]:not(.active)', {
  timeout: 5000,
})
const activeUp = true

await page.click('button.stop')
await page.waitForSelector('button.start', { timeout: 10000 })

const result = {
  check: 'T-087 keyboard PTZ in Chromium',
  active_down: activeDown,
  active_up: activeUp,
  ptz_start_requests: ptzStarts,
  ptz_stop_requests: ptzStops,
  ok: activeDown && activeUp && ptzStarts === 1 && ptzStops === 1,
}
await mkdir(dirname(resultFile), { recursive: true })
await writeFile(resultFile, JSON.stringify(result, null, 2) + '\n', 'utf8')
console.log(JSON.stringify(result))
await browser.close()
