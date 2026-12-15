import assert from 'node:assert/strict'
import { AxeBuilder } from '@axe-core/playwright'
import { chromium } from 'playwright'

const site = process.env.PREVIEW_URL || 'http://127.0.0.1:8080/'
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined })
async function audit(viewport, theme) {
  const context = await browser.newContext({ viewport, colorScheme: theme })
  const page = await context.newPage()
  try {
    await page.addInitScript(theme => localStorage.setItem('darkMode', String(theme === 'dark')), theme)
    const errors = new Set()
    page.on('pageerror', e => errors.add(e.message))
    page.on('console', e => {
      if (e.type() === 'error' || e.text().includes('[Vue warn]')) errors.add(e.text())
    })
    page.on('response', r => { if (r.status() >= 400) errors.add(`HTTP ${r.status()} ${r.url()}`) })
    page.on('requestfailed', r => {
      // Chromium intentionally cancels navigation requests promoted to downloads.
      if (!(r.isNavigationRequest() && new URL(r.url()).pathname.startsWith('/api/media/file/') &&
          r.failure()?.errorText === 'net::ERR_ABORTED')) errors.add(`${r.failure()?.errorText} ${r.url()}`)
    })
    await page.route('**/*', r => {
      if (new URL(r.request().url()).origin === new URL(site).origin) return r.continue()
      errors.add('Unexpected external request: ' + r.request().url())
      return r.abort()
    })
    async function checkLayout() {
      await page.evaluate(async () => {
        await document.fonts.ready
        await new Promise(resolve => requestAnimationFrame(resolve))
        await Promise.allSettled(document.getAnimations().filter(a => a instanceof CSSTransition).map(a => a.finished))
      })
      const problems = await page.locator('.server-page').evaluate(root => {
        const bad = []
        const edge = document.documentElement.clientWidth
        if (document.documentElement.scrollWidth > edge + 1) bad.push('viewport overflow')
        if (root.innerText.includes(String.fromCharCode(0xfffd))) bad.push('replacement character')
        for (const n of root.querySelectorAll('input,select,textarea,.server-badge,pre,code,.server-result')) {
          const r = n.getBoundingClientRect()
          if (!r.width || !r.height) continue
          if (r.x < -1 || r.right > edge + 1) bad.push(n.tagName + ' outside viewport')
          if (n.tagName !== 'INPUT' && n.scrollWidth > n.clientWidth + 1 && getComputedStyle(n).display !== 'inline')
            bad.push(n.tagName + ' content overflow')
        }
        return bad
      })
      assert.deepEqual(problems, [])
      const report = await new AxeBuilder({page}).include('.server-page').withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()
      assert.deepEqual(report.violations.map(v => [v.id,v.nodes.map(n => [n.target, n.failureSummary])]), [])
    }
    function audioFixture() {
      const samples = 4000, data = Buffer.alloc(44 + samples * 2)
      data.write('RIFF', 0); data.writeUInt32LE(data.length - 8, 4)
      data.write('WAVEfmt ', 8); data.writeUInt32LE(16, 16)
      data.writeUInt16LE(1, 20); data.writeUInt16LE(1, 22)
      data.writeUInt32LE(8000, 24); data.writeUInt32LE(16000, 28)
      data.writeUInt16LE(2, 32); data.writeUInt16LE(16, 34)
      data.write('data', 36); data.writeUInt32LE(samples * 2, 40)
      return data
    }
    await page.goto(site)
    await page.getByRole('heading', { name: /Server Tools/ }).waitFor()
    assert.equal(await page.locator('.server-indicator').count(), 4)
    async function route(path, expected) {
      await page.goto(site + '#/' + path)
      await page.getByRole('heading', { name: expected, exact: true }).waitFor()
      if (process.env.SMOKE_PASSWORD && await page.getByRole('heading', {name:'Server sign-in'}).isVisible()) {
        await page.getByLabel('Server password').fill(process.env.SMOKE_PASSWORD)
        await page.getByRole('button', {name:'Sign in'}).click()
      }
    }
    for (const [path, title] of [
        ['media-downloader', 'Universal Media Downloader'],
        ['network-inspector', 'Network, DNS & TLS Inspector'],
        ['web-reader', 'Web Page to Markdown'],
        ['server-media-converter', 'Native FFmpeg Converter'],
      ]) {
        await route(path, title)
        await page.locator('.server-panel').first().waitFor()
        const choices = page.locator('.server-panel input:is([type=checkbox], [type=radio])')
        assert.equal(await choices.count(), path === 'server-media-converter' ? 1 : 0)
        await checkLayout()
        if (path !== 'server-media-converter') continue
        const box = page.getByRole('checkbox', {name:'Extract audio only'})
        const label = page.getByText('Extract audio only', {exact:true})
        const a = await box.boundingBox(), b = await label.boundingBox()
        assert.equal(a.width, 18)
        assert.equal(a.height, 18)
        assert.equal(b.x - a.x - a.width, 10)
        assert(Math.abs(a.y + a.height / 2 - b.y - b.height / 2) <= 1)
        await label.click()
        assert(await box.isChecked())
        assert.equal(await page.getByLabel('Output format').inputValue(), 'mp3')
        await box.press('Space')
        assert(!(await box.isChecked()))
    }
    await page.getByLabel('Output format').selectOption('mp3')
    await page.getByLabel('Local video or audio').setInputFiles({
      name: 'tone.wav', mimeType:'audio/wav', buffer: audioFixture(),
    })
    const upload = page.waitForResponse(r => r.url().includes('/api/convert?') && r.request().method() === 'POST')
    await page.getByRole('button', {name:'Convert on server'}).click()
    assert.equal((await upload).status(), 202)
    await page.getByRole('heading', {name:'Complete'}).waitFor({timeout:20000})
    const file = await page.getByRole('link',{name:'Download file'}).getAttribute('href')
    const download = await page.request.get(new URL(file, site).href)
    assert.equal(download.status(), 200)
    assert(download.headers()['content-disposition'].startsWith('attachment;'))
    assert((await download.body()).length > 100)
    console.log('Real upload, native FFmpeg, job progress and file download passed')

    await route('media-downloader', 'Universal Media Downloader')
    await page.getByText('Download history', {exact:true}).waitFor()
    const historyLink = page.locator('a[download][href="' + file + '"]')
    assert.equal(await historyLink.getAttribute('download'), 'Converted media.mp3')
    const [saved] = await Promise.all([page.waitForEvent('download'), historyLink.click()])
    assert.equal(saved.suggestedFilename(), 'Converted media.mp3')
    assert.equal(await saved.failure(), null)
    await page.getByText('Operator options').click()
    await page.getByRole('button',{name:'Update yt-dlp'}).click()
    await page.getByText(/never installs code from a web request/).waitFor()
    await page.route('**/api/media/info', r => r.fulfill({ status:202, json:{id:'fixture',kind:'info',status:'queued'} }))
    await page.route('**/api/jobs/fixture', r => r.fulfill({ json:{id:'fixture',kind:'info',status:'complete',percent:100,info:{
      title:'Browser media fixture', playlist:false, duration:12,
      formats:[{id:'sample',ext:'mp4',height:720,video:true,audio:true}], thumbnail:null,
    }}}))
    await page.getByLabel('Video or playlist URL').fill('https://media.example.org/sample')
    await page.getByRole('button',{name:'Fetch Info'}).click()
    await page.getByRole('heading',{name:'Browser media fixture'}).waitFor()
    await page.getByLabel('Download format').selectOption('format')
    await page.getByLabel('Available formats').selectOption('sample')
    await checkLayout()

    await route('network-inspector', 'Network, DNS & TLS Inspector')
    await page.route('**/api/network/inspect', r => {
      assert.deepEqual(r.request().postDataJSON(), {target:'example.org',ports:[80,443]})
      return r.fulfill({json:{
        host:'example.org', addresses:['192.0.2.1'], dns:{A:['192.0.2.1']},
        tcp:[{port:80,status:'open',elapsed_ms:2},{port:443,status:'closed',elapsed_ms:3}],
        http:[{chain:[{url:'https://example.org/',status:200,elapsed_ms:23,headers:{'content-type':'text/html'}}]}],
      }})
    })
    await page.getByLabel('Hostname, public IP, or HTTP(S) URL').fill('example.org')
    await page.getByLabel('Optional TCP ports').fill('80,443')
    await page.getByRole('button',{name:'Inspect host'}).click()
    await page.getByText(/200 · 23 ms/).waitFor()
    await page.getByText('80 · open · 2 ms').waitFor()
    await page.getByText('443 · closed · 3 ms').waitFor()
    await checkLayout()

    await route('web-reader', 'Web Page to Markdown')
    const longUrl = 'https://example.org/' + 'a'.repeat(1200)
    async function checkWrap() {
      const overflow = await page.locator('.reader-output, .reader-output textarea, .reader-output pre, .reader-output a')
        .evaluateAll(nodes => nodes.filter(n => n.scrollWidth > n.clientWidth + 1).map(n => n.tagName))
      assert.deepEqual(overflow, [])
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    }
    await page.route('**/api/reader', r => r.fulfill({json:{
      title:'Reader fixture',url:longUrl,markdown:'# ' + longUrl,text:longUrl,
      metadata:[{name:'og:url',content:longUrl}],links:[{url:longUrl,text:longUrl}],
    }}))
    await page.getByLabel('Public web page URL').fill('https://example.org/article')
    await page.getByRole('button',{name:'Extract page'}).click()
    await page.getByRole('heading',{name:'Reader fixture'}).waitFor()
    assert.equal(await page.getByLabel('Markdown output').inputValue(), '# ' + longUrl)
    await page.locator('.reader-output summary').first().click()
    await page.locator('.reader-output summary').last().click()
    await checkWrap()
    await page.getByRole('button',{name:'Plain text'}).click()
    assert.equal(await page.getByLabel('Plain text output').inputValue(), longUrl)
    await checkWrap()
    await checkLayout()
    assert.deepEqual([...errors], [])
    console.log(`4 server scenarios passed: ${theme} ${viewport.width}×${viewport.height}`)
    console.log('Media metadata, network display and reader UI exercised with deterministic upstream fixtures')
  } finally { await page.context().close() }
}
try {
  for (const theme of ['light', 'dark']) {
    for (const viewport of [{width:1440,height:900}, {width:375,height:812}]) {
      await audit(viewport, theme)
    }
  }
} finally {
  await browser.close()
}
