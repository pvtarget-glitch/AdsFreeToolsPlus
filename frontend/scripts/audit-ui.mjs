import assert from 'node:assert/strict'
import { readFile, writeFile } from 'node:fs/promises'
import { chromium } from 'playwright'
import { AxeBuilder } from '@axe-core/playwright'
import { preview } from 'vite'
import { scenarios, exclusions } from './audit-fixtures.mjs'

const source = await readFile(new URL('../src/config/tools.js', import.meta.url), 'utf8')
const all = ['/', '/about', '/support', '/privacy', ...new Set(Array.from(source.matchAll(/\bto:\s*['"]([^'"]+)/g), m => m[1]))]
const paths = process.env.AUDIT_PATHS ? all.filter(p => process.env.AUDIT_PATHS.split(',').includes(p)) : all
assert(paths.length)
for (const path of all)
  assert(scenarios[path] || exclusions[path], 'Missing explicit audit fixture or exclusion: ' + path)
const server = process.env.PREVIEW_URL ? null : await preview({ build: {outDir: process.env.AUDIT_OUT_DIR || 'dist'}, preview: { host: '127.0.0.1', port: 4195 }, logLevel: 'error' })
const site = process.env.PREVIEW_URL || server.resolvedUrls.local[0]
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, args: ['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'] })
const results = []
const matrix = (process.env.AUDIT_MATRIX || 'light:desktop,light:mobile,dark:desktop,dark:mobile').split(',')
const widths = {desktop: {width: 1440, height: 900}, mobile: {width: 375, height: 812}}
const tasks = matrix.flatMap(key => paths.map(path => [key, path]))
const report = process.env.AUDIT_REPORT || 'audit-ui-results.json'

async function inspect(page, viewport, state) {
  const issues = await page.evaluate((viewport) => {
    const problems = []
    const app = document.querySelector('main') ?? document.body
    if (document.documentElement.scrollWidth > viewport + 2) problems.push('document width ' + document.documentElement.scrollWidth)
    if (app.innerText.includes('�')) problems.push('replacement character in page text')
    for (const el of app.querySelectorAll('input:not([type=hidden]),textarea,select,button,.badge,pre,code,[class*=result],[class*=output]')) {
      const r = el.getBoundingClientRect()
      if (!r.width || !r.height) continue
      const css = getComputedStyle(el)
      if (css.visibility === 'hidden' || css.display === 'none') continue
      if (typeof el.value === 'string' && el.value.includes('�')) problems.push('replacement character in ' + el.tagName)
      if (r.right > viewport + 2 || r.left < -2) {
        let contained = false
        for (let parent = el.parentElement; parent; parent = parent.parentElement) {
          if (/auto|scroll|hidden|clip/.test(getComputedStyle(parent).overflowX)) {
            const box = parent.getBoundingClientRect()
            if (box.left >= -2 && box.right <= viewport + 2) contained = true
            break
          }
        }
        if (!contained) problems.push('outside viewport: ' + el.tagName + '.' + el.className + ' [' + r.left.toFixed(0) + ', ' + r.right.toFixed(0) + ']')
      }
      if (/^(checkbox|radio)$/.test(el.type) && (r.width > 40 || r.height > 40)) problems.push('oversized ' + el.type + ': ' + r.width + '×' + r.height)
    }
    return [...new Set(problems)]
  }, viewport)
  return issues.map(x => state + ': ' + x)
}

async function run([key, path]) {
  const [theme, device] = key.split(':')
  const viewport = widths[device]
  const context = await browser.newContext({ viewport, colorScheme: theme, serviceWorkers: 'block' })
  await context.addInitScript(theme => localStorage.setItem('darkMode', String(theme === 'dark')), theme)
  if (path === '/tools/screen-recorder') await context.addInitScript(() => {
    // Replace the picker only, not the application recorder or its output.
    navigator.mediaDevices.getDisplayMedia = async () => {
      const canvas = document.createElement('canvas')
      canvas.width = canvas.height = 64
      const ctx = canvas.getContext('2d')
      ctx.fillStyle = '#1d4ed8'
      ctx.fillRect(0, 0, 64, 64)
      const stream = canvas.captureStream(10)
      const timer = setInterval(() => {
        if (stream.getVideoTracks()[0].readyState === 'ended') return clearInterval(timer)
        ctx.fillRect(0, 0, 64, 64)
      }, 100)
      return stream
    }
  })
  const page = await context.newPage()
  page.setDefaultTimeout(5000)
  const errors = []
  const manual = []
  const entry = { theme, device, path, scenario: 'not-run', errors, manual }
  page.on('pageerror', e => errors.push('pageerror: ' + e.message))
  page.on('console', m => { if (m.type() === 'error' || m.text().includes('[Vue warn]')) errors.push('console: ' + m.text()) })
  page.on('requestfailed', r => { if (r.failure()?.errorText !== 'net::ERR_ABORTED') errors.push('requestfailed: ' + r.url() + ' ' + r.failure()?.errorText) })
  page.on('response', r => { if (r.status() >= 400) errors.push('HTTP ' + r.status() + ' ' + r.url()) })
  await page.route('**/*', route => {
    const url = new URL(route.request().url())
    if (url.origin === new URL(site).origin || !/^https?:$/.test(url.protocol)) return route.continue()
    const fixture = scenarios[path]?.requests?.[url.origin + url.pathname]
    if (fixture) return route.fulfill(fixture)
    errors.push('Uncontrolled request: ' + url.origin + url.pathname)
    return route.abort()
  })
  try {
    await page.goto(site + '#' + path, { waitUntil: 'domcontentloaded', timeout: 20000 })
    await page.waitForFunction(path => document.querySelector('#app')?.__vue_app__?.config.globalProperties.$route?.path === path && document.querySelector('main h1'), path, {timeout: 8000})
    await page.waitForFunction(
      theme => document.querySelector('.app-shell')?.classList.contains('dark-mode') === (theme === 'dark'),
      theme, {timeout: 3000},
    )
    assert.equal(await page.evaluate(() => innerWidth), viewport.width)
    await page.evaluate(() => document.fonts.ready.then(() => true))
    errors.push(...await inspect(page, viewport.width, 'initial'))
    if (scenarios[path]) {
      await scenarios[path].run(page)
      entry.scenario = 'passed'
      errors.push(...await inspect(page, viewport.width, 'result'))
    } else {
      entry.scenario = 'excluded'
      entry.reason = exclusions[path]
    }
    if (!process.env.AUDIT_GEOMETRY_ONLY) {
      // Measure the settled state, not the low-opacity middle of a fade-in.
      // Leave infinite animations (spinners etc.) alone.
      await page.waitForFunction(() => document.getAnimations().every(animation => {
        const finite = Number.isFinite(animation.effect?.getComputedTiming().endTime)
        return !finite || (!animation.pending && animation.playState !== 'running')
      }), null, {timeout: 5000})
      const result = await new AxeBuilder({page}).withRules(['color-contrast']).analyze()
      for (const rule of result.violations)
        for (const node of rule.nodes) errors.push('contrast: ' + node.target.join(' ') + ' ' + node.failureSummary)
      for (const rule of result.incomplete)
        for (const node of rule.nodes) manual.push(node.target.join(' '))
    }
  } catch (e) {
    entry.scenario = 'failed'
    errors.push(e.message)
  } finally { await context.close() }
  entry.errors = [...new Set(errors)]
  results.push(entry)
  if (results.length % 50 === 0) console.log('Audited ' + results.length + ' / ' + (paths.length * matrix.length) + ' configurations')
  if (entry.errors.length) console.error(key, path, entry.errors.join('; '))
}

try {
  const count = Math.min(4, Number(process.env.AUDIT_WORKERS) || 4)
  await Promise.all(Array.from({length: count}, async () => {
    while (tasks.length) await run(tasks.shift())
  }))
} finally {
  await browser.close()
  await server?.close()
  results.sort((a,b) => (a.path+a.theme+a.device).localeCompare(b.path+b.theme+b.device))
  await writeFile(report, JSON.stringify(results, null, 2) + '\n')
  console.log(JSON.stringify({routes: paths.length, checks: results.length, scenarios: results.filter(x => x.scenario === 'passed').length, excluded: results.filter(x => x.scenario === 'excluded').length, failed: results.filter(x => x.errors.length).length, manualContrast: results.reduce((n,x) => n+x.manual.length, 0), report}))
  if (results.some(x => x.errors.length)) process.exitCode = 1
}
