import { promises as fs } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { expect, test } from '@playwright/test'

const here = path.dirname(fileURLToPath(import.meta.url))
const resultFile = path.resolve(
  here,
  '..',
  '..',
  'eval',
  'results',
  't120_browser_check.json',
)

const pixel = Buffer.from(
  'iVBORw0KGgoAAAANSUhEUgAAACgAAAAoCAIAAAADnC86AAAASUlEQVR4nO3NsQEAIAzDsOL/f4Y5D7gD0QM6d3aw9E5jDV6VGmvwqtRYg1elxhq8KjXW4FWpsQavSo01eFVqrMGrUmMNXjWfxw/cfAFPWYMDWQAAAABJRU5ErkJggg==',
  'base64',
)

test('three-page navigation and history search in the browser', async ({
  page,
}) => {
  const steps: Record<string, boolean> = {}

  // Analyze list -> new -> detail -> back -> search -> open -> delete
  await page.goto('/analyze')
  await expect(page.locator('h1')).toHaveText('ວິເຄະ')
  expect(await page.locator('a.new-button').getAttribute('href')).toBe(
    '/analyze/new',
  )
  await page.click('a.new-button')
  await expect(page).toHaveURL(/\/analyze\/new$/)
  await expect(page.locator('h1')).toContainText('ວິເຄາະຮູບໃໝ່')
  steps.analyze_list_to_new = true

  await page.setInputFiles('input[type="file"]', {
    name: 't120-test.png',
    mimeType: 'image/png',
    buffer: pixel,
  })
  await page.click('button.analyze')
  await expect(page).toHaveURL(/\/analyses\/\d+$/, { timeout: 30_000 })
  await expect(page.locator('h1')).toContainText('t120-test.png')
  steps.analyze_upload_to_detail = true

  await page.click('a.back-link')
  await expect(page).toHaveURL(/\/analyze$/)
  await expect(page.locator('.item')).toContainText('t120-test.png')
  steps.analyze_detail_back_to_list = true

  await page.fill('form.history-search input', 't120')
  await page.click('form.history-search button[type="submit"]')
  await expect(page).toHaveURL(/\/analyze\?q=t120$/)
  await expect(page.locator('.item')).toContainText('t120-test.png')
  steps.analyze_search = true

  await page.click('.item')
  await expect(page).toHaveURL(/\/analyses\/\d+\?q=t120$/)
  await page.click('button.delete')
  await page.click('.dialog .danger')
  await expect(page).toHaveURL(/\/analyze\?q=t120$/)
  steps.analyze_delete_back_to_list = true

  // Video list -> new -> back
  await page.goto('/video')
  await expect(page.locator('h1')).toHaveText('ວິດີໂອ')
  expect(await page.locator('a.new-button').getAttribute('href')).toBe(
    '/video/new',
  )
  await page.click('a.new-button')
  await expect(page).toHaveURL(/\/video\/new$/)
  await expect(page.locator('h1')).toContainText('ວິດີໂອໃໝ່')
  expect(
    await page.locator('nav a').nth(2).getAttribute('class'),
  ).toContain('router-link-active')
  await page.click('a.back-link')
  await expect(page).toHaveURL(/\/video$/)
  steps.video_list_new_back = true

  // Camera list -> new -> back
  await page.goto('/camera')
  await expect(page.locator('h1')).toHaveText('ກ້ອງ')
  expect(await page.locator('a.new-button').getAttribute('href')).toBe(
    '/camera/new',
  )
  await page.click('a.new-button')
  await expect(page).toHaveURL(/\/camera\/new$/)
  await expect(page.locator('h1')).toContainText('session ໃໝ່')
  expect(
    await page.locator('nav a').nth(3).getAttribute('class'),
  ).toContain('router-link-active')
  await page.click('a.back-link')
  await expect(page).toHaveURL(/\/camera$/)
  steps.camera_list_new_back = true

  const ok = Object.values(steps).every(Boolean)
  await fs.mkdir(path.dirname(resultFile), { recursive: true })
  await fs.writeFile(
    resultFile,
    JSON.stringify(
      {
        check: 'T-120 three-page navigation and search (Chromium, real API)',
        steps,
        ok,
      },
      null,
      2,
    ) + '\n',
    'utf8',
  )
  expect(ok).toBe(true)
})
