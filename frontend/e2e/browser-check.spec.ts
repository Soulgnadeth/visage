import { expect, test } from '@playwright/test'
import type { APIRequestContext, Page } from '@playwright/test'
import { Buffer } from 'node:buffer'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const dataFile = (name: string) => path.join(here, '..', '..', 'eval', 'data', name)
const landscape = path.join(here, 'fixtures', 'landscape.png')
const fiveFaces = path.join(here, 'fixtures', 'five-faces.jpg')

const OBAMA = ['t007_obama_2009.jpg', 't007_obama_2012.jpg', 'ref_obama_3b.jpg']
const BIDEN = ['t007_biden_2021.jpg', 'ref_biden_2013.jpg', 'ref_biden_3c.jpg']
const MERKEL = [
  'ref_merkel_2016.jpg',
  'ref_merkel_2019.jpg',
  'ref_merkel_summit.jpg',
]

type Upload = string | { name: string; mimeType: string; buffer: Buffer }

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
    const full = path.isAbsolute(file) ? file : dataFile(file)
    const upload = await request.post(
      `/api/v1/persons/${person.id}/references`,
      {
        multipart: {
          files: {
            name: path.basename(full),
            mimeType: 'image/jpeg',
            buffer: fs.readFileSync(full),
          },
        },
      },
    )
    expect(upload.ok()).toBeTruthy()
  }
}

async function analyze(page: Page, file: Upload): Promise<void> {
  await page.goto('/analyze')
  await page.locator('input[aria-label="ຮູບທີ່ຈະວິເຄາະ"]').setInputFiles(file)
  await page.getByRole('button', { name: 'ວິເຄາະຮູບ' }).click()
  await expect(page.getByText(/ວິເຄາະສຳເລັດ/)).toBeVisible()
}

async function latestAnalysis(request: APIRequestContext) {
  const body = await (
    await request.get('/api/v1/analyses?page=1&page_size=1')
  ).json()
  return body.items[0] as { id: number; original_filename: string }
}

test.describe.configure({ mode: 'serial' })

test.describe('T-065 browser check', () => {
  test.beforeAll(async ({ request }) => {
    await resetAll(request)
  })

  test('US-005 create a person and reject a duplicate name', async ({
    page,
  }) => {
    await page.goto('/people')
    await expect(page.getByText('ບໍ່ພົບບຸກຄົນ')).toBeVisible()

    await page.getByRole('button', { name: 'ເພີ່ມບຸກຄົນ' }).click()
    await page.locator('input[name="name"]').fill('Test Person')
    await page.locator('select[name="category"]').selectOption('artist')
    await page.getByRole('button', { name: 'ບັນທຶກ' }).click()

    await expect(
      page.getByRole('link', { name: /Test Person/ }),
    ).toBeVisible()

    await page.getByRole('button', { name: 'ເພີ່ມບຸກຄົນ' }).click()
    await page.locator('input[name="name"]').fill('test person')
    await page.getByRole('button', { name: 'ບັນທຶກ' }).click()

    await expect(page.getByText('ມີຊື່ນີ້ແລ້ວ.')).toBeVisible()
    await expect(page.locator('.card-link')).toHaveCount(1)
  })

  test('US-006/US-007 add references, keep a mixed batch, edit the person', async ({
    page,
  }) => {
    await page.goto('/people')
    await page.getByRole('link', { name: /Test Person/ }).click()
    await expect(page.getByRole('heading', { name: 'Test Person' })).toBeVisible()

    await page
      .locator('input[aria-label="ຮູບອ້າງອິງ"]')
      .setInputFiles([
        dataFile('ref_obama_3b.jpg'),
        dataFile('test_group_oval.jpg'),
        landscape,
      ])
    await page.locator('.uploader').getByRole('button', { name: 'ອັບໂຫຼດ' }).click()

    await expect(page.getByText('✓ ref_obama_3b.jpg — ເພີ່ມແລ້ວ')).toBeVisible()
    await expect(
      page.getByText(/test_group_oval.jpg — ຮູບມີຫຼາຍກວ່າໜຶ່ງໜ້າ/),
    ).toBeVisible()
    await expect(
      page.getByText(/landscape.png — ບໍ່ພົບໜ້າໃນຮູບ./),
    ).toBeVisible()

    await page.getByRole('button', { name: 'ແກ້ໄຂ' }).click()
    await page.locator('input[name="name"]').fill('Test Person Edited')
    await page.locator('select[name="category"]').selectOption('football_player')
    await page.getByRole('button', { name: 'ບັນທຶກ' }).click()

    await expect(
      page.getByRole('heading', { name: 'Test Person Edited' }),
    ).toBeVisible()
    await expect(page.getByText('ນັກກິລາບານເຕະ')).toBeVisible()

    await page.goto('/people')
    await expect(
      page.getByRole('link', { name: /Test Person Edited/ }),
    ).toBeVisible()
  })

  test('US-008 delete a reference and a person only after confirmation', async ({
    page,
  }) => {
    await page.goto('/people')
    await page.getByRole('link', { name: /Test Person Edited/ }).click()

    await page.locator('.reference').getByRole('button', { name: 'ລຶບອອກ' }).click()
    await expect(page.getByText('ລຶບຮູບອ້າງອິງ?')).toBeVisible()
    await page.locator('.dialog').getByRole('button', { name: 'ຍົກເລີກ' }).click()
    await expect(page.locator('.reference')).toHaveCount(1)

    await page.locator('.reference').getByRole('button', { name: 'ລຶບອອກ' }).click()
    await page.locator('.dialog').getByRole('button', { name: 'ລຶບອອກ' }).click()
    await expect(page.getByText('ຍັງບໍ່ມີຮູບອ້າງອິງ')).toBeVisible()

    await page.getByRole('button', { name: 'ລຶບບຸກຄົນ' }).click()
    await page.locator('.dialog').getByRole('button', { name: 'ຍົກເລີກ' }).click()
    await expect(
      page.getByRole('heading', { name: 'Test Person Edited' }),
    ).toBeVisible()

    await page.getByRole('button', { name: 'ລຶບບຸກຄົນ' }).click()
    await page.locator('.dialog').getByRole('button', { name: 'ລຶບ' }).click()
    await expect(page).toHaveURL(/\/people$/)
    await expect(page.locator('.card-link')).toHaveCount(0)
  })

  test('US-001 upload shows a loading state, results, and accepts a drop', async ({
    page,
  }) => {
    await page.goto('/analyze')
    await page.route('**/api/v1/analyses', async (route) => {
      if (route.request().method() === 'POST') {
        await new Promise((resolve) => setTimeout(resolve, 700))
      }
      await route.continue()
    })

    await page
      .locator('input[aria-label="ຮູບທີ່ຈະວິເຄາະ"]')
      .setInputFiles(dataFile('test_obama_dnc.jpg'))
    await page.getByRole('button', { name: 'ວິເຄາະຮູບ' }).click()

    await expect(page.getByText('ກຳລັງວິເຄາະຮູບ…')).toBeVisible()
    await expect(page.getByText(/ວິເຄາະສຳເລັດ/)).toBeVisible()
    await page.unroute('**/api/v1/analyses')

    await expect(page.locator('svg rect')).toHaveCount(1)
    await page.locator('.row').first().hover()
    await expect(page.locator('.label')).toHaveText(/^ບໍ່ຮູ້ຈັກ/)

    const base64 = fs.readFileSync(dataFile('t007_obama_2012.jpg')).toString('base64')
    await page.evaluate(
      ({ name, content }) => {
        const bytes = Uint8Array.from(atob(content), (char) => char.charCodeAt(0))
        const file = new File([bytes], name, { type: 'image/jpeg' })
        const transfer = new DataTransfer()
        transfer.items.add(file)
        document
          .querySelector('.dropzone')
          ?.dispatchEvent(
            new DragEvent('drop', { dataTransfer: transfer, bubbles: true }),
          )
      },
      { name: 'dropped.jpg', content: base64 },
    )
    await expect(page.getByText('ເລືອກແລ້ວ: dropped.jpg')).toBeVisible()
  })

  test('US-001 bad files are rejected with clear messages', async ({ page }) => {
    await page.goto('/analyze')

    await page.locator('input[aria-label="ຮູບທີ່ຈະວິເຄາະ"]').setInputFiles({
      name: 'notes.jpg',
      mimeType: 'image/jpeg',
      buffer: Buffer.from('plain text'),
    })
    await page.getByRole('button', { name: 'ວິເຄາະຮູບ' }).click()
    await expect(page.getByText('ຮູບບໍ່ຮອງຮັບ ຫຼື ເສຍຫາຍ.')).toBeVisible()

    await page.locator('input[aria-label="ຮູບທີ່ຈະວິເຄາະ"]').setInputFiles({
      name: 'big.jpg',
      mimeType: 'image/jpeg',
      buffer: Buffer.alloc(11 * 1024 * 1024),
    })
    await expect(page.getByText('ຮູບໃຫຍ່ເກີນຂີດຈຳກັດ 10 MB.')).toBeVisible()
  })

  test('enrol the three gallery identities', async ({ page, request }) => {
    await enroll(request, 'Barack Obama', OBAMA)
    await enroll(request, 'Joe Biden', BIDEN)
    await enroll(request, 'Angela Merkel', MERKEL)
    const persons = await (
      await request.get('/api/v1/persons?page=1&page_size=100')
    ).json()
    expect(persons.total).toBe(3)

    await page.goto('/people')
    await expect(page.locator('.card-link')).toHaveCount(3)
    const card = page.locator('.card-link', { hasText: 'Barack Obama' })
    await expect(card).toContainText('ອື່ນໆ')
    await expect(card).toContainText('3 ຮູບ')
    await expect(card.locator('img')).toBeVisible()
  })

  test('US-002 five faces produce five boxes', async ({ page }) => {
    await analyze(page, fiveFaces)
    await expect(page.locator('svg rect')).toHaveCount(5)
    await expect(page.locator('.row')).toHaveCount(5)
  })

  test('US-002/US-003 boxes, labels, hover sync and resize alignment', async ({
    page,
    request,
  }) => {
    await analyze(page, dataFile('test_group_oval.jpg'))

    const latest = await latestAnalysis(request)
    const detail = await (
      await request.get(`/api/v1/analyses/${latest.id}`)
    ).json()
    const named = detail.faces.filter(
      (face: { person: unknown }) => face.person !== null,
    )
    expect(named.length).toBe(2)
    for (const face of named) {
      expect(face.similarity).toBeGreaterThanOrEqual(detail.threshold_used)
    }

    await expect(page.locator('svg rect')).toHaveCount(2)
    await page.locator('.row', { hasText: 'Barack Obama' }).hover()
    await expect(page.locator('.label')).toContainText('Barack Obama')
    await expect(page.locator('.label')).toContainText('%')
    await page.locator('.row', { hasText: 'Joe Biden' }).hover()
    await expect(page.locator('.label')).toContainText('Joe Biden')

    await page.locator('.row').first().hover()
    await expect(page.locator('rect.active')).toHaveCount(1)

    const image = page.locator('.overlay img')
    const rect = page.locator('svg rect').first()
    const ratio = async () => {
      const imageBox = await image.boundingBox()
      const rectBox = await rect.boundingBox()
      return rectBox!.width / imageBox!.width
    }
    const before = await ratio()
    await page.setViewportSize({ width: 1024, height: 768 })
    await page.waitForTimeout(300)
    const after = await ratio()
    expect(Math.abs(before - after)).toBeLessThan(0.02)
    await expect(page.locator('svg rect')).toHaveCount(2)
  })

  test('US-003 unknown identities are labelled Unknown', async ({ page }) => {
    await analyze(page, dataFile('test_trump.jpg'))
    await page.locator('.row').first().hover()
    await expect(page.locator('.label')).toHaveText(/^ບໍ່ຮູ້ຈັກ/)

    await analyze(page, dataFile('test_putin.jpg'))
    await page.locator('.row').first().hover()
    await expect(page.locator('.label')).toHaveText(/^ບໍ່ຮູ້ຈັກ/)
  })

  test('US-004 no-face and empty-gallery messages', async ({ page, request }) => {
    await analyze(page, landscape)
    await expect(
      page.getByRole('heading', { name: 'ບໍ່ພົບໜ້າ' }),
    ).toBeVisible()
    const saved = await latestAnalysis(request)
    const savedDetail = await (
      await request.get(`/api/v1/analyses/${saved.id}`)
    ).json()
    expect(savedDetail.face_count).toBe(0)

    const persons = await (
      await request.get('/api/v1/persons?page=1&page_size=100')
    ).json()
    for (const person of persons.items) {
      await request.delete(`/api/v1/persons/${person.id}`)
    }

    await analyze(page, dataFile('test_biden_glasses.jpg'))
    await expect(page.getByText('ເພີ່ມບຸກຄົນໃນຄັງຮູບ')).toBeVisible()
    await page.locator('.row').first().hover()
    await expect(page.locator('.label')).toHaveText(/^ບໍ່ຮູ້ຈັກ/)

    await enroll(request, 'Barack Obama', OBAMA)
    await enroll(request, 'Joe Biden', BIDEN)
    await enroll(request, 'Angela Merkel', MERKEL)
  })

  test('US-009/US-010 assign, correct and mark unknown; changes persist', async ({
    page,
    request,
  }) => {
    await analyze(page, dataFile('test_trump.jpg'))
    const latest = await latestAnalysis(request)

    await page.locator('.assign').first().click()
    const dialog = page.locator('.dialog')
    await expect(dialog.locator('input[type="checkbox"]')).toBeChecked()
    await dialog.locator('button.person', { hasText: 'Barack Obama' }).click()
    await dialog.locator('input[type="checkbox"]').uncheck()
    await dialog.getByRole('button', { name: 'ກຳນົດ' }).click()
    await expect(page.locator('.row').first()).toContainText('Barack Obama')

    await page.goto(`/analyses/${latest.id}`)
    await expect(page.locator('.row').first()).toContainText('Barack Obama')

    await page.locator('.assign').first().click()
    await page
      .locator('.dialog button.person', { hasText: 'Joe Biden' })
      .click()
    await page.locator('.dialog input[type="checkbox"]').uncheck()
    await page.locator('.dialog').getByRole('button', { name: 'ກຳນົດ' }).click()
    await expect(page.locator('.row').first()).toContainText('Joe Biden')
    await page.reload()
    await expect(page.locator('.row').first()).toContainText('Joe Biden')

    await page.locator('.assign').first().click()
    await page
      .locator('.dialog')
      .getByRole('button', { name: 'ໝາຍວ່າບໍ່ຮູ້ຈັກ' })
      .click()
    await expect(page.locator('.row').first()).toContainText('ບໍ່ຮູ້ຈັກ')
    await page.reload()
    await expect(page.locator('.row').first()).toContainText('ບໍ່ຮູ້ຈັກ')
  })

  test('US-011/US-012 history order, reopen and delete with confirmation', async ({
    page,
    request,
  }) => {
    const list = (
      await (
        await request.get('/api/v1/analyses?page=1&page_size=100')
      ).json()
    ).items as { id: number; original_filename: string; face_count: number }[]

    await page.goto('/analyze')
    await expect(page.locator('.history .item')).toHaveCount(list.length)
    const newest = page.locator('.history .item').first()
    await expect(newest.locator('img')).toBeVisible()
    await expect(newest).toContainText('ໜ້າ')
    await expect(newest).toContainText(/\d{4}/)

    await newest.click()
    await expect(page.locator('svg rect')).toHaveCount(list[0].face_count)
    await expect(page.locator('.row')).toHaveCount(list[0].face_count)

    await page.getByRole('button', { name: 'ລຶບການວິເຄາະ' }).click()
    await page.locator('.dialog').getByRole('button', { name: 'ຍົກເລີກ' }).click()
    await expect(page.locator('.result')).toBeVisible()

    await page.getByRole('button', { name: 'ລຶບການວິເຄາະ' }).click()
    await page.locator('.dialog').getByRole('button', { name: 'ລຶບ' }).click()
    await expect(page).toHaveURL(/\/analyze$/)
    const remaining = await (await request.get('/api/v1/analyses')).json()
    expect(remaining.total).toBe(list.length - 1)
  })

  test('US-013 threshold validation and persistence', async ({
    page,
    request,
  }) => {
    const oldAnalysis = await latestAnalysis(request)
    const oldBefore = await (
      await request.get(`/api/v1/analyses/${oldAnalysis.id}`)
    ).json()
    expect(oldBefore.threshold_used).toBeCloseTo(0.4)

    await page.goto('/settings')
    const number = page.locator('input.number')

    await number.fill('0.6')
    await page.getByRole('button', { name: 'ບັນທຶກ' }).click()
    await expect(page.getByText('ບັນທຶກການຕັ້ງຄ່າແລ້ວ.')).toBeVisible()
    let settings = await (await request.get('/api/v1/settings')).json()
    expect(settings.match_threshold).toBeCloseTo(0.6)

    await number.fill('1.5')
    await page.getByRole('button', { name: 'ບັນທຶກ' }).click()
    await expect(
      page.getByText('ໃສ່ຂີດຈຳກັດລະຫວ່າງ 0.00 ຫາ 1.00.'),
    ).toBeVisible()
    settings = await (await request.get('/api/v1/settings')).json()
    expect(settings.match_threshold).toBeCloseTo(0.6)

    await analyze(page, dataFile('test_obama_dnc.jpg'))
    const latest = await latestAnalysis(request)
    const detail = await (
      await request.get(`/api/v1/analyses/${latest.id}`)
    ).json()
    expect(detail.threshold_used).toBeCloseTo(0.6)

    const oldAfter = await (
      await request.get(`/api/v1/analyses/${oldAnalysis.id}`)
    ).json()
    expect(oldAfter.threshold_used).toBeCloseTo(0.4)

    await request.put('/api/v1/settings', { data: { match_threshold: 0.4 } })
  })

  test('NFR-007 every page fits at 1024 px', async ({ page, request }) => {
    await page.setViewportSize({ width: 1024, height: 768 })
    const persons = await (await request.get('/api/v1/persons')).json()
    const analyses = await (
      await request.get('/api/v1/analyses?page_size=1')
    ).json()
    const routes = [
      '/',
      '/about',
      '/analyze',
      '/people',
      `/people/${persons.items[0].id}`,
      `/analyses/${analyses.items[0].id}`,
      '/settings',
    ]

    for (const route of routes) {
      await page.goto(route)
      const overflow = await page.evaluate(
        () =>
          document.documentElement.scrollWidth -
          document.documentElement.clientWidth,
      )
      expect(overflow, `horizontal overflow at ${route}`).toBeLessThanOrEqual(1)
    }
  })
})
