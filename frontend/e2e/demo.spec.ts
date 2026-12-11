import { expect, test } from '@playwright/test'
import type { APIRequestContext, Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const dataFile = (name: string) => path.join(here, '..', '..', 'eval', 'data', name)
const shots = path.join(here, '..', '..', 'eval', 'screenshots')

const OBAMA = ['t007_obama_2009.jpg', 't007_obama_2012.jpg', 'ref_obama_3b.jpg']
const BIDEN = ['t007_biden_2021.jpg', 'ref_biden_2013.jpg', 'ref_biden_3c.jpg']
const MERKEL = [
  'ref_merkel_2016.jpg',
  'ref_merkel_2019.jpg',
  'ref_merkel_summit.jpg',
]

async function resetAll(request: APIRequestContext): Promise<void> {
  const analyses = await (
    await request.get('/api/v1/analyses?page=1&page_size=100')
  ).json()
  for (const item of analyses.items ?? []) {
    await request.delete(`/api/v1/analyses/${item.id}`)
  }
  const persons = await (
    await request.get('/api/v1/persons?page=1&page_size=100')
  ).json()
  for (const item of persons.items ?? []) {
    await request.delete(`/api/v1/persons/${item.id}`)
  }
  await request.put('/api/v1/settings', { data: { match_threshold: 0.4 } })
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

async function analyze(page: Page, file: string): Promise<void> {
  await page.goto('/analyze')
  await page.locator('input[aria-label="ຮູບທີ່ຈະວິເຄາະ"]').setInputFiles(file)
  await page.getByRole('button', { name: 'ວິເຄາະຮູບ' }).click()
  await expect(page.getByText(/ວິເຄາະສຳເລັດ/)).toBeVisible()
}

test.describe.configure({ mode: 'serial' })

test('demo walkthrough', async ({ page, request }, testInfo) => {
  test.skip(
    testInfo.project.name !== 'chromium',
    'the report screenshots are captured once, in Chromium',
  )
  fs.mkdirSync(shots, { recursive: true })
  const shot = async (name: string) => {
    await page.screenshot({ path: path.join(shots, name), fullPage: true })
  }

  await resetAll(request)

  await page.goto('/people')
  await expect(page.getByText('ບໍ່ພົບບຸກຄົນ')).toBeVisible()
  await shot('01-people-empty.png')

  await enroll(request, 'Barack Obama', OBAMA)
  await enroll(request, 'Joe Biden', BIDEN)
  await enroll(request, 'Angela Merkel', MERKEL)

  await page.reload()
  await expect(page.locator('.card-link')).toHaveCount(3)
  await shot('02-people.png')

  await page.getByRole('link', { name: /Barack Obama/ }).click()
  await expect(page.locator('.reference')).toHaveCount(3)
  await shot('03-person-detail.png')

  await analyze(page, dataFile('test_group_oval.jpg'))
  await page.getByLabel('ສະແດງກອບທັງໝົດ').check()
  await shot('04-group-result.png')

  await page.locator('.row').first().hover()
  await shot('05-hover-sync.png')

  await analyze(page, dataFile('test_trump.jpg'))
  await page.locator('.assign').first().click()
  await expect(page.locator('.dialog')).toBeVisible()
  await shot('06-assign-dialog.png')

  await page.locator('.dialog label', { hasText: 'ບຸກຄົນໃໝ່' }).click()
  await page.locator('.dialog input[type="text"]').fill('Donald Trump')
  await page.locator('.dialog select').selectOption('other')
  await page.locator('.dialog').getByRole('button', { name: 'ກຳນົດ' }).click()
  await expect(page.locator('.row').first()).toContainText('Donald Trump')
  await shot('07-tagged.png')

  await page.goto('/analyze')
  await expect(page.locator('.history .item').first()).toBeVisible()
  await shot('08-history.png')

  await page.locator('.history .item').first().click()
  await expect(page.locator('.result')).toBeVisible()
  const newest = await (await request.get('/api/v1/analyses?page_size=1')).json()
  await page.goto(`/analyses/${newest.items[0].id}`)
  await expect(page.locator('h1')).toBeVisible()
  await shot('09-analysis-detail.png')

  await page.goto('/settings')
  await expect(page.locator('input.number')).toBeVisible()
  await shot('10-settings.png')

  const files = fs.readdirSync(shots).filter((name) => name.endsWith('.png'))
  expect(files).toHaveLength(10)
})
