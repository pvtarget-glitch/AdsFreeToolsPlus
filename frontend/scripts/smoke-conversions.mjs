import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { chromium } from 'playwright'
import { PDFDocument } from 'pdf-lib'
import { preview } from 'vite'

const base = process.env.VITE_BASE || '/AdsFreeTools/'
const host = '127.0.0.1'
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
})
let server
try {
  if (!process.env.PREVIEW_URL)
    server = await preview({ base, preview: { host, port: 4174 } })
  const site =
    process.env.PREVIEW_URL ||
    'http://' + host + ':' + server.httpServer.address().port + base
  const page = await browser.newPage({ serviceWorkers: 'block' })
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('response', (r) => {
    if (!r.ok() && r.status() >= 400) errors.push(r.status() + ' ' + r.url())
  })
  await page.route('**/*', (route) => {
    const url = new URL(route.request().url())
    if (
      ['http:', 'https:'].includes(url.protocol) &&
      url.origin !== new URL(site).origin
    ) {
      errors.push('Unexpected request: ' + url.origin)
      return route.abort()
    }
    return route.continue()
  })

  async function open(path) {
    const route = '/tools/' + path
    await page.goto(site + '#' + route)
    await page.waitForFunction(route => {
      const app = document.querySelector('#app')
      return app?.__vue_app__?.config.globalProperties.$route?.path === route &&
        app.querySelector('main h1')?.textContent.trim()
    }, route, { timeout: 10000 })
  }
  await open('csv-to-json')
  await page.selectOption('#delimiter', { label: 'Tab' })
  await page.fill('#input', 'name\tcity\nAda\tLondon')
  assert.deepEqual(
    JSON.parse(await page.locator('textarea').nth(1).inputValue()),
    [{ name: 'Ada', city: 'London' }],
  )
  await open('json-to-csv')
  await page.selectOption('#delimiter', { label: 'Tab' })
  await page.fill('#input', '[{"name":"Ada","city":"London"}]')
  const csv = await page.locator('textarea').nth(1).inputValue()
  assert.equal(csv, '"name"\t"city"\n"Ada"\t"London"')

  const pdf = await PDFDocument.create()
  pdf.addPage().drawText('Local PDF check', { x: 60, y: 680 })
  const fixture = {
    name: 'smoke.pdf',
    mimeType: 'application/pdf',
    buffer: Buffer.from(await pdf.save()),
  }
  await open('pdf-to-text')
  await page.locator('#file-input').setInputFiles(fixture)
  await page.waitForFunction(
    () =>
      document
        .querySelector('main textarea')
        ?.value.includes('Local PDF check'),
    null,
    { timeout: 15000 },
  )
  await open('pdf-to-images')
  await page.locator('#file-input').setInputFiles(fixture)
  await page.locator('.btn-convert').click()
  await page.waitForFunction(
    () =>
      !![...document.images].find(
        (img) =>
          img.src.startsWith('data:image/') && img.complete && img.naturalWidth,
      ),
    null,
    { timeout: 15000 },
  )

  await open('border-radius')
  await page.locator('.slider-group.tl input').fill('87')
  assert.equal(await page.locator('.preview-box').evaluate(el => el.style.borderTopLeftRadius), '87px')
  assert.equal(await page.locator('.preview-box').evaluate(el => el.style.borderTopRightRadius), '50px')

  await open('image-compressor')
  const icon = await readFile(new URL('../public/icon-192.png', import.meta.url))
  await page.locator('#file-input').setInputFiles({ name: 'smoke.png', mimeType: 'image/png', buffer: icon })
  await page.waitForFunction(() => !!document.querySelector('.img-box img[alt="Compressed"]')?.naturalWidth)
  await page.evaluate(() => window.dispatchEvent(new Event('beforeinstallprompt', { cancelable: true })))
  for (const dark of [false, true]) {
    const actualTheme = await page.locator('.app-shell').evaluate(el => el.classList.contains('dark-mode'))
    if (actualTheme !== dark) await page.locator('.theme-toggle').click()
    for (const selector of ['.btn-install', '.badge:not(.success)', '.badge.success']) {
      const row = await page.locator(selector).evaluate(el => {
        const { color, backgroundColor } = getComputedStyle(el)
        const luminance = rgb => rgb.match(/\d+/g).slice(0, 3).map(Number)
          .map(c => c / 255).map(c => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4)
          .reduce((sum, c, i) => sum + c * [0.2126, 0.7152, 0.0722][i], 0)
        const fg = luminance(color), bg = luminance(backgroundColor)
        return { color, ratio: (Math.max(fg, bg) + 0.05) / (Math.min(fg, bg) + 0.05) }
      })
      assert.equal(row.color, 'rgb(255, 255, 255)')
      assert(row.ratio >= 4.5, 'Insufficient contrast: ' + selector + ' ratio=' + row.ratio)
    }
  }

  // Use a clean context with the generated PWA service worker enabled.
  const offline = await browser.newContext()
  const offlinePage = await offline.newPage()
  await offlinePage.goto(site + '#/tools/json-formatter')
  await offlinePage.waitForFunction(() => !!navigator.serviceWorker.controller, null, {timeout: 30000})
  await offline.setOffline(true)
  await offlinePage.reload()
  await offlinePage.locator('#input').waitFor()
  await offline.close()

  assert.deepEqual(errors, [])
  console.log(
    'CSV/TSV conversion, same-origin PDF text/image conversion, interactive styles, and offline PWA reload passed',
  )
} finally {
  await browser.close()
  await server?.close()
}
