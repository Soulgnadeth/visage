import { defineConfig } from '@playwright/test'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const runDir = path.join(os.tmpdir(), `visage-e2e-${Date.now()}`)

const env: Record<string, string> = {}
for (const [key, value] of Object.entries(process.env)) {
  if (value !== undefined) env[key] = value
}
env.VISAGE_DB_PATH = path.join(runDir, 'visage.db')
env.VISAGE_STORAGE_DIR = path.join(runDir, 'storage')

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  workers: 1,
  timeout: 90_000,
  expect: { timeout: 20_000 },
  reporter: [
    ['list'],
    [
      'json',
      {
        outputFile: path.join(here, '..', 'eval', 'results', 't065_playwright.json'),
      },
    ],
  ],
  use: {
    baseURL: 'http://127.0.0.1:5175',
    viewport: { width: 1366, height: 900 },
    trace: 'off',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'edge', use: { browserName: 'chromium', channel: 'msedge' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
  ],
  webServer: [
    {
      command:
        'npm run dev -- --host 127.0.0.1 --port 5175 --strictPort --bypass-lock',
      url: 'http://127.0.0.1:5175',
      reuseExistingServer: false,
      timeout: 120_000,
      cwd: here,
    },
    {
      command: `"${path.join(here, '..', '.venv', 'Scripts', 'python.exe')}" -m uvicorn app.main:app --port 8000`,
      url: 'http://127.0.0.1:8000/api/v1/health',
      reuseExistingServer: false,
      timeout: 180_000,
      cwd: path.join(here, '..', 'backend'),
      env,
    },
  ],
})
