import { expect, test } from '@playwright/test'
import type { APIRequestContext, Locator, Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const dataFile = (name: string) =>
  path.join(here, '..', '..', 'eval', 'data', name)
const outFile = path.join(
  here,
  '..',
  '..',
  'eval',
  'data',
  'demo',
  'visage-demo-walkthrough.webm',
)

const OBAMA = ['t007_obama_2009.jpg', 't007_obama_2012.jpg', 'ref_obama_3b.jpg']
const BIDEN = ['t007_biden_2021.jpg', 'ref_biden_2013.jpg', 'ref_biden_3c.jpg']
const MERKEL = [
  'ref_merkel_2016.jpg',
  'ref_merkel_2019.jpg',
  'ref_merkel_summit.jpg',
]

test.use({
  video: {
    mode: 'on',
    size: { width: 1280, height: 720 },
    fps: 30,
  },
  viewport: { width: 1280, height: 720 },
})

test.describe.configure({ mode: 'serial' })

async function resetAll(request: APIRequestContext): Promise<void> {
  const analyses = await (
    await request.get('/api/v1/analyses?page=1&page_size=100')
  ).json()
  for (const item of analyses.items ?? []) {
    await request.delete(`/api/v1/analyses/${item.id}`)
  }
  const videos = await (
    await request.get('/api/v1/video-analyses?page=1&page_size=100')
  ).json()
  for (const item of videos.items ?? []) {
    await request.delete(`/api/v1/video-analyses/${item.id}`)
  }
  const persons = await (
    await request.get('/api/v1/persons?page=1&page_size=100')
  ).json()
  for (const item of persons.items ?? []) {
    await request.delete(`/api/v1/persons/${item.id}`)
  }
  await request.put('/api/v1/settings', {
    data: { match_threshold: 0.4 },
  })
}

async function enroll(
  request: APIRequestContext,
  name: string,
  files: string[],
): Promise<void> {
  const response = await request.post('/api/v1/persons', {
    data: { name, category: 'other' },
  })
  expect(response.ok()).toBeTruthy()
  const person = await response.json()
  for (const file of files) {
    const upload = await request.post(
      `/api/v1/persons/${person.id}/references`,
      {
        multipart: {
          files: {
            name: file,
            mimeType: 'image/jpeg',
            buffer: fs.readFileSync(dataFile(file)),
          },
        },
      },
    )
    expect(upload.ok()).toBeTruthy()
  }
}

async function pause(page: Page, ms = 1500): Promise<void> {
  await page.waitForTimeout(ms)
}

/** Draw a short-lived ring where the click lands, so the video shows it. */
async function clickAt(page: Page, target: Locator): Promise<void> {
  await target.scrollIntoViewIfNeeded()
  const box = await target.boundingBox()
  if (box) {
    await page.evaluate(
      ({ x, y }) => {
        const ring = document.createElement('div')
        ring.style.cssText = [
          'position:fixed',
          `left:${x - 16}px`,
          `top:${y - 16}px`,
          'width:32px',
          'height:32px',
          'border:3px solid #2563eb',
          'border-radius:50%',
          'background:rgba(37,99,235,0.22)',
          'pointer-events:none',
          'z-index:2147483647',
          'transition:opacity 0.3s',
        ].join(';')
        document.body.appendChild(ring)
        setTimeout(() => {
          ring.style.opacity = '0'
          setTimeout(() => ring.remove(), 350)
        }, 900)
      },
      { x: box.x + box.width / 2, y: box.y + box.height / 2 },
    )
  }
  await target.click()
}

async function chooseFile(page: Page, file: string): Promise<void> {
  const chooserPromise = page.waitForEvent('filechooser')
  await clickAt(page, page.getByRole('button', { name: 'ເລືອກຮູບ' }))
  const chooser = await chooserPromise
  await chooser.setFiles(file)
}

async function analyze(page: Page, file: string): Promise<void> {
  await page.goto('/analyze')
  await pause(page, 800)
  await chooseFile(page, file)
  await expect(page.getByText(/ເລືອກແລ້ວ/)).toBeVisible()
  await pause(page, 1500)
  await clickAt(page, page.getByRole('button', { name: 'ວິເຄາະຮູບ' }))
  await expect(page.getByText(/ວິເຄາະສຳເລັດ/)).toBeVisible()
  await page.locator('.result .image').scrollIntoViewIfNeeded()
  await pause(page, 4000)
}

test.describe('seed data', () => {
  test('prepare gallery and video result', async ({ request }, testInfo) => {
    test.skip(
      testInfo.project.name !== 'chromium',
      'the seed data is created once, in Chromium',
    )
    test.skip(
      !process.env.VISAGE_RECORD,
      'set VISAGE_RECORD=1 to record the demo clip',
    )
    test.setTimeout(180_000)

    await resetAll(request)
    await enroll(request, 'Barack Obama', OBAMA)
    await enroll(request, 'Joe Biden', BIDEN)
    await enroll(request, 'Angela Merkel', MERKEL)

    const clip = fs.readFileSync(
      dataFile(path.join('demo', 'demo_obama_connected_20s.webm')),
    )
    const videoUpload = await request.post('/api/v1/video-analyses', {
      multipart: {
        video: {
          name: 'demo_obama_connected_20s.webm',
          mimeType: 'video/webm',
          buffer: clip,
        },
      },
    })
    expect(videoUpload.ok()).toBeTruthy()
  })
})

test.describe('record demo', () => {
  test('record demo walkthrough', async ({ page }, testInfo) => {
    test.skip(
      testInfo.project.name !== 'chromium',
      'the walkthrough is recorded once, in Chromium',
    )
    test.skip(
      !process.env.VISAGE_RECORD,
      'set VISAGE_RECORD=1 to record the demo clip',
    )
    test.setTimeout(180_000)

    fs.mkdirSync(path.dirname(outFile), { recursive: true })
    const video = page.video()
    if (!video) {
      throw new Error('video recording is not enabled for this page')
    }

    await page.goto('/')
    await expect(page.locator('h1').first()).toBeVisible()
    await pause(page, 3000)

    await page.goto('/people')
    await expect(page.locator('.card-link')).toHaveCount(3)
    await pause(page, 2500)

    await page.getByRole('link', { name: /Barack Obama/ }).click()
    await expect(page.locator('.reference')).toHaveCount(3)
    await pause(page, 2500)

    await analyze(page, dataFile('test_group_oval.jpg'))
    await page.getByLabel('ສະແດງກອບທັງໝົດ').check()
    await expect(page.locator('.result .image')).toBeVisible()
    await page.locator('.result .image').scrollIntoViewIfNeeded()
    await pause(page, 2500)
    await page.locator('.row').first().hover()
    await pause(page, 2500)

    await analyze(page, dataFile('test_trump.jpg'))
    await clickAt(page, page.locator('.assign').first())
    await expect(page.locator('.dialog')).toBeVisible()
    await pause(page, 1200)
    await page.locator('.dialog label', { hasText: 'ບຸກຄົນໃໝ່' }).click()
    await page.locator('.dialog input[type="text"]').fill('Donald Trump')
    await page.locator('.dialog select').selectOption('other')
    await pause(page, 1200)
    await clickAt(
      page,
      page.locator('.dialog').getByRole('button', { name: 'ກຳນົດ' }),
    )
    await expect(page.locator('.row').first()).toContainText('Donald Trump')
    await pause(page, 2500)

    await page.goto('/analyze')
    await expect(page.locator('.history .item').first()).toBeVisible()
    await page.locator('.history').scrollIntoViewIfNeeded()
    await pause(page, 1500)
    await clickAt(page, page.locator('.history .item').first())
    await expect(page.locator('.result')).toBeVisible()
    await pause(page, 2500)

    await page.goto('/video')
    await expect(page.locator('.history .item').first()).toBeVisible()
    await clickAt(page, page.locator('.history .item').first())
    await expect(page.locator('.result')).toBeVisible()
    await pause(page, 3500)
    await page.mouse.wheel(0, 400)
    await pause(page, 2000)

    await page.goto('/settings')
    await expect(page.locator('input.number')).toBeVisible()
    await pause(page, 2500)

    await page.close()
    await video.saveAs(outFile)
  })
})
