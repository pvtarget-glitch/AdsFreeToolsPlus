// Run from the project root after npm run build. Vue dev metadata proves
// actual component mounts. The production pass checks direct entry and reload.
import assert from 'node:assert/strict'
import { readdir, writeFile } from 'node:fs/promises'
import { chromium } from 'playwright'
import { AxeBuilder } from '@axe-core/playwright'
import { createServer, preview } from 'vite'

const base = process.env.VITE_BASE || '/'
const host = '127.0.0.1'
const files = (await readdir('src/tools', { recursive: true })).filter((f) =>
  f.endsWith('.vue'),
)
assert(files.length > 0, 'No src/tools/*.vue components found')
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
})
let dev, prod
const errors = new Set(),
  mounted = new Set(),
  skipped = new Set()
function address(server) {
  return 'http://' + host + ':' + server.httpServer.address().port + base
}

// Adapter for common tools.js layouts. Match this to the real schema and
// route prefix before integration; never silently skip an unknown row.
function catalog(module) {
  const groups =
    module.tools ?? module.default ?? module.categories ?? module.toolCategories
  const rows = []
  function add(item, category = 'Other') {
    if (Array.isArray(item)) return item.forEach((tool) => add(tool, category))
    assert(item && typeof item === 'object', 'Unrecognized tool record')
    if (item.tools || item.items)
      return add(item.tools || item.items, item.name || item.title || category)
    const name = item.name || item.title
    const path =
      item.to || item.path || item.route || (item.slug && '/tools/' + item.slug)
    assert(
      typeof name === 'string' &&
        typeof path === 'string' &&
        path.startsWith('/') &&
        !path.startsWith('//') &&
        !path.includes('#'),
      'Adapt catalog() to this record: ' + JSON.stringify(item),
    )
    rows.push({
      name,
      path,
      category: item.category?.name || item.category || category,
    })
  }
  if (Array.isArray(groups)) add(groups)
  else
    for (const [label, group] of Object.entries(groups ?? {})) add(group, label)
  assert(
    rows.length && rows.length === new Set(rows.map((t) => t.path)).size,
    'Empty or duplicate routes',
  )
  return rows
}

async function checkPage(page, url, path) {
  await page.goto(url + '#' + path, { waitUntil: 'domcontentloaded' })
  await page.waitForFunction(
    (path) => {
      const app = document.querySelector('#app')
      const route = app?.__vue_app__?.config.globalProperties.$route
      return (
        route?.matched?.length &&
        route.path === path &&
        app.querySelector('main h1')?.textContent.trim()
      )
    },
    path,
    { timeout: 8000 },
  )
  assert.equal(new URL(page.url()).hash, '#' + path)
}

async function checkPwa(page, url) {
  await page.goto(url)
  const manifestUrl = await page
    .locator('link[rel="manifest"]')
    .evaluate((e) => e.href)
  assert(manifestUrl.startsWith(url), 'PWA manifest must respect base')
  const manifestResponse = await page.request.get(manifestUrl)
  assert(manifestResponse.ok(), 'Missing manifest')
  const manifest = await manifestResponse.json()
  for (const field of ['start_url', 'scope']) {
    if (manifest[field])
      assert(
        new URL(manifest[field], manifestUrl).href.startsWith(url),
        'Invalid ' + field,
      )
  }
  const icons = (manifest.icons || []).map(
    (icon) => new URL(icon.src, manifestUrl).href,
  )
  assert(icons.length, 'No PWA icons')
  icons.push(
    ...(await page
      .locator('link[rel~="icon"],link[rel="apple-touch-icon"]')
      .evaluateAll((els) => els.map((e) => e.href))),
  )
  for (const icon of new Set(icons)) {
    assert(icon.startsWith(url), 'Icon outside base: ' + icon)
    const r = await page.request.get(icon)
    assert(
      r.ok() && r.headers()['content-type']?.startsWith('image/'),
      'Invalid icon: ' + icon,
    )
  }
}

try {
  dev = await createServer({
    base,
    server: { host, port: 5173, open: false },
    logLevel: 'error',
  })
  await dev.listen()
  if (!process.env.PREVIEW_URL)
    prod = await preview({
      base,
      preview: { host, port: 4173, open: false },
      logLevel: 'error',
    })
  const site = process.env.PREVIEW_URL || address(prod)
  const devUrl = address(dev)
  const index = await browser.newPage()
  await index.goto(devUrl)
  const config = await index.evaluate(
    async (url) => JSON.parse(JSON.stringify(await import(url))),
    devUrl + 'src/config/tools.js',
  )
  const rows = catalog(config)
  const selected = process.env.SMOKE_PATHS
    ? rows.filter((tool) =>
        process.env.SMOKE_PATHS.split(',').includes(tool.path),
      )
    : rows
  assert(selected.length, 'No selected smoke routes')
  await index.close()
  console.log(
    rows.length + ' configured routes, ' + files.length + ' component files',
  )
  const workers = Math.max(
    1,
    Math.min(4, Number(process.env.SMOKE_WORKERS) || 4),
  )
  const buckets = Array.from({ length: workers }, (_, i) =>
    selected.filter((_, n) => n % workers === i),
  )
  async function checkBucket(rows, bucket) {
    const colors = new Map()
    for (const theme of ['light', 'dark']) {
      const context = await browser.newContext({
        colorScheme: theme,
        serviceWorkers: 'block',
      })
      // Adjust the storage key to match the application's theme store.
      await context.addInitScript(
        (theme) => localStorage.setItem('darkMode', String(theme === 'dark')),
        theme,
      )
      const page = await context.newPage()
      let current = theme + ' home'
      page.on('pageerror', (e) =>
        errors.add(current + ' runtime: ' + e.message),
      )
      page.on('console', (m) => {
        if (m.type() === 'error' || m.text().includes('[Vue warn]'))
          errors.add(current + ' ' + m.text())
      })
      page.on('response', (r) => {
        if (r.status() >= 400)
          errors.add(current + ' HTTP ' + r.status() + ' ' + r.url())
      })
      await page.route('**/*', (route) => {
        const url = new URL(route.request().url())
        if (
          ['http:', 'https:'].includes(url.protocol) &&
          ![new URL(site).origin, new URL(devUrl).origin].includes(url.origin)
        ) {
          errors.add(current + ' third-party request: ' + url.origin)
          return route.abort()
        }
        return route.continue()
      })
      if (theme === 'light' && bucket === 0) await checkPwa(page, site)
      for (const [ordinal, { path }] of rows.entries()) {
        current = theme + ' ' + path
        if (ordinal % 10 === 0)
          console.log(current, ordinal + 1, '/', rows.length)
        try {
          if (theme === 'light') {
            await checkPage(page, devUrl, path)
            await page.waitForFunction(
              () => {
                const files = new Set()
                for (const el of document.querySelectorAll('#app *')) {
                  for (let vm = el.__vueParentComponent; vm; vm = vm.parent) {
                    const f = vm.type.__file
                      ?.replaceAll('\\', '/')
                      .split('/src/tools/')[1]
                    if (f && vm.isMounted && !vm.isUnmounted) files.add(f)
                  }
                }
                window.__smokeMounted = [...files]
                return files.size
              },
              null,
              { timeout: 5000 },
            )
            for (const file of await page.evaluate(() => window.__smokeMounted))
              mounted.add(file)
          }
          await checkPage(page, site, path)
          await page.reload({ waitUntil: 'domcontentloaded' })
          await page.waitForFunction(
            (path) => {
              const app = document.querySelector('#app')
              return (
                app?.__vue_app__?.config.globalProperties.$route?.path ===
                  path && app.querySelector('main h1')?.textContent.trim()
              )
            },
            path,
            { timeout: 8000 },
          )
          await page.evaluate(() => document.fonts.ready.then(() => true))
          const palette = await page.evaluate(() =>
            ['html', 'body', '.app-shell', 'h1'].map((sel) => {
              const el = document.querySelector(sel)
              return (
                el && [
                  getComputedStyle(el).color,
                  getComputedStyle(el).backgroundColor,
                ]
              )
            }),
          )
          if (theme === 'light') colors.set(path, JSON.stringify(palette))
          else if (colors.get(path) === JSON.stringify(palette))
            errors.add(
              current + ' unchanged theme: check storage key or theme selector',
            )
          const result = await new AxeBuilder({ page })
            .withRules(['color-contrast'])
            .analyze()
          for (const rule of result.violations)
            for (const node of rule.nodes)
              errors.add(
                current +
                  ' contrast ' +
                  node.target.join(' ') +
                  ' ' +
                  node.failureSummary,
              )
          for (const rule of result.incomplete)
            for (const node of rule.nodes)
              skipped.add(current + ' manual review: ' + node.target.join(' '))
        } catch (e) {
          console.error(current, e.message)
          errors.add(current + ': ' + e.message)
        }
      }
      await context.close()
    }
  }
  await Promise.all(buckets.filter((rows) => rows.length).map(checkBucket))
  for (const f of process.env.SMOKE_PATHS ? [] : files)
    if (!mounted.has(f.replaceAll('\\', '/'))) errors.add('Not mounted: ' + f)
  console.log(
    'Mounted ' +
      mounted.size +
      '/' +
      files.length +
      ' files, ' +
      errors.size +
      ' errors, ' +
      skipped.size +
      ' contrast manual checks',
  )
  for (const s of skipped) console.warn(s)
  for (const e of errors) console.error(e)
  if (errors.size) process.exitCode = 1
  else if (process.argv.includes('--catalog')) {
    const byCategory = Map.groupBy
      ? Map.groupBy(rows, (t) => t.category)
      : rows.reduce(
          (m, t) => m.set(t.category, [...(m.get(t.category) || []), t]),
          new Map(),
        )
    const output = [...byCategory]
      .map(
        ([category, items]) =>
          '### ' +
          category +
          '\n\n' +
          items
            .map(
              (t) =>
                '- [' +
                t.name +
                '](https://pvtarget-glitch.github.io/AdsFreeTools/#' +
                t.path +
                ')',
            )
            .join('\n'),
      )
      .join('\n\n')
    await writeFile('tool-list.md', output + '\n', { flag: 'wx' })
  }
} finally {
  await browser.close()
  await dev?.close()
  await prod?.close()
}
