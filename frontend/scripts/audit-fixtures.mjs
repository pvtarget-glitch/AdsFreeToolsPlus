import assert from 'node:assert/strict'
import { PDFDocument } from 'pdf-lib'
export const scenarios = {}
export const exclusions = {}
const tool = (id, run, requests) => { scenarios['/tools/' + id] = {run, requests} }
const btn = (p, name) => p.getByRole('button', {name}).first()
const checkText = (p, text) => p.waitForFunction(t => document.querySelector('main').innerText.includes(t), text, {timeout: 3000})
const result = async (p, sel, expected) => {
  await p.waitForFunction(([s,t]) => (document.querySelector(s)?.value ?? document.querySelector(s)?.textContent)?.includes(t), [sel, expected], {timeout: 4000})
}
const convert = (id, sel, input, out, expect, action) => tool(id, async p => {
  await p.fill(sel,input)
  if (action) await btn(p,action).click()
  await result(p,out,expect)
})
const headline = (path, name) => {scenarios[path] = {run: p => p.locator('main h1').filter({hasText:name}).waitFor({timeout:3000})}}
scenarios['/'] = {run: async p => {
 const favorite = p.locator('main .fav-btn').first()
 await favorite.click()
 await p.getByRole('heading', {name:/Favorites/}).waitFor()
 const active = p.locator('main .fav-btn[aria-pressed="true"]').first()
 assert.equal(await active.getAttribute('title'),'Remove from favorites')
 const contrast = await active.evaluate(button => {
  const bg = getComputedStyle(button.parentElement.querySelector('.tool-card')).backgroundColor
  const linear = rgb => rgb.match(/\d+/g).slice(0,3).map(n=>Number(n)/255).reduce((sum,x,i) =>
   sum+[.2126,.7152,.0722][i]*(x<=.04045? x/12.92 : ((x+.055)/1.055)**2.4),0)
  const l = [bg,getComputedStyle(button).color].map(linear).sort((a,b)=>a-b)
  return (l[1]+.05)/(l[0]+.05)
 })
 assert(contrast>=3, `Active favorite star contrast: ${contrast.toFixed(2)}:1`)
}}
headline('/about', /About/i)
headline('/support', /Support/i)
headline('/privacy', /Privacy/i)
convert('json-formatter','#input','{"key":"Привет"}','#output','"key": "Привет"')
convert('yaml-to-json','#input','city: Paris','#output','"city": "Paris"')
convert('json-to-yaml','main textarea','{"fruit":"pear"}','main textarea[readonly]','fruit: pear')
convert('xml-to-json','#input','<person>Marie</person>','#output','Marie')
convert('html-to-markdown','#input','<h2>Audit test</h2>','#output','## Audit test',/Convert/)
convert('markdown-to-html','#input','## Audit test','#output','<h2>Audit test</h2>')
convert('text-cleaner','#input','alpha   beta','#output','alpha beta',/Clean All/)
tool('binary-converter',async p=>{await p.getByPlaceholder('Hello World').fill('Я👋');await result(p,'main textarea[placeholder="01001000..."]','11010000 10101111 11110000 10011111 10010001 10001011')})
convert('caesar-cipher','main textarea','Hello 👋','main textarea[readonly]','Uryyb 👋')
tool('base64-encoder',async p=>{
 const source = 'Привет 👋'
 const encoded = Buffer.from(source).toString('base64')
 await p.locator('main textarea').first().fill(source)
 await result(p,'main textarea[readonly]',encoded)
 await p.getByRole('button',{name:'Decode',exact:true}).first().click()
 await p.locator('main textarea').first().fill(encoded)
 await result(p,'main textarea[readonly]',source)
})
convert('html-entities','main textarea','<person>','main textarea[readonly]','&lt;person&gt;')
convert('morse-code','main textarea','SOS','main textarea[readonly]','... --- ...')
convert('url-encoder','main textarea','green tea 👋','main textarea[readonly]','green%20tea%20%F0%9F%91%8B')
convert('slug-generator','main textarea','Hello Vue!','main input[readonly]','hello-vue')
convert('string-reverser','main textarea','B👩🏽‍💻е́','main .output','е́👩🏽‍💻B')
convert('instagram-bio','main textarea','Az3 Я👋','main .font-preview','𝐀𝐳𝟑 Я👋')
convert('meta-tags','main input','Audit title','main pre','Audit title')
convert('svg-optimizer','main textarea','<svg xmlns="http://www.w3.org/2000/svg"><rect width="8" height="9"/></svg>','main textarea[readonly]','<svg',/Optimize/)
tool('csv-to-json',async p=>{await p.selectOption('#delimiter',{label:'Tab'});await p.fill('#input','name\tcity\nAda\tLondon');await result(p,'#output','London');assert.deepEqual(JSON.parse(await p.locator('#output').inputValue()),[{name:'Ada',city:'London'}])})
tool('json-to-csv',async p=>{await p.selectOption('#delimiter',{label:'Tab'});await p.fill('#input','[{"name":"Ada","city":"London"}]');await result(p,'#output','"Ada"\t"London"')})
tool('http-status',async p=>{await p.fill('main input','404');await checkText(p,'Not Found')})
tool('word-counter',async p=>{await p.fill('#text','alpha beta\nalpha');assert.equal(await p.locator('.stat-value').first().textContent(),'3')})
tool('diff-checker',async p=>{await p.fill('#original','apples');await p.fill('#modified','pears');await btn(p,/Compare/).click();await checkText(p,'pears')})
tool('twitter-splitter',async p=>{
 const emoji='👩🏽‍💻'
 await p.fill('main textarea','Unicode '+emoji+' line')
 await checkText(p,'Unicode '+emoji+' line (1/1)')
 await p.fill('main textarea',emoji.repeat(64))
 const tweets=await p.locator('.tweet-body').allTextContents()
 assert(tweets.length>1)
 const content=tweets.map(t=>t.replace(/ \(\d+\/\d+\)$/,''))
 assert(tweets.every(t=>t.length<=280))
 assert(content.every(t=>t.length % emoji.length===0))
 assert.equal(content.join(''),emoji.repeat(64))
})
tool('char-frequency',async p=>{await p.fill('#input','👩🏽‍💻👩🏽‍💻É');await checkText(p,'66.7%')})
tool('url-parser',async p=>{const long='a'.repeat(1200);await p.fill('main input','https://example.net:8443/'+long+'?q=green#anchor');await checkText(p,'example.net');await checkText(p,long)})
tool('regex-tester',async p=>{await p.fill('#regex','[0-9]+');await p.fill('#testString','id=4207');await checkText(p,'4207')})
tool('hash-generator',async p=>{await p.fill('#input','abc');await checkText(p,'900150983cd24fb0d6963f7d28e17f72')})
tool('timestamp-converter',async p=>{await p.fill('#timestamp','1704067200');await checkText(p,'1704067200000')})
tool('aspect-ratio',async p=>{await btn(p,'4:3').click();await result(p,'.visual-preview .box','4:3')})
tool('number-base',async p=>{await p.fill('#inputValue','255');await checkText(p,'11111111')})
tool('cron-generator',async p=>{await btn(p,/Every 5 min/).click();await checkText(p,'*/5')})
tool('random-number',async p=>{await p.locator('main input').first().fill('713');await p.locator('main input').last().fill('713');await btn(p,/Generate Number/).click();await result(p,'.result-display','713')})
tool('password-generator',async p=>{await btn(p,/Generate New Password/).click();assert.ok((await p.locator('input.password-output').inputValue()).length>=8)})
tool('uuid-generator',async p=>{await p.fill('#quantity','2');await btn(p,/Generate UUIDs/).click();await p.waitForFunction(()=>new Set(document.querySelector('main').innerText.match(/[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}/ig)).size===2)})
tool('hashtag-generator',async p=>{await p.fill('main input','travel');await btn(p,/Generate/).click();await checkText(p,'#travel')})
tool('lorem-generator',async p=>{await btn(p,/Generate Lorem/).click();await checkText(p,'Lorem ipsum')})
tool('name-generator',async p=>{await btn(p,/Generate Name/).click();await btn(p,'Clear').waitFor({timeout:3000})})
tool('stopwatch',async p=>{await btn(p,'Start').click();await btn(p,'Lap').click();await btn(p,'Stop').click();await btn(p,'Reset').click()})
tool('border-radius',async p=>{await p.locator('main input[type=range]').first().fill('73');await checkText(p,'73px')})
tool('box-shadow-generator',async p=>{await p.locator('main input[type=range]').first().fill('71');await checkText(p,'71px')})
tool('gradient-generator',async p=>{await p.locator('main input[type=range]').first().fill('71');await checkText(p,'71deg')})
tool('css-triangle',async p=>{await p.locator('main input[type=range]').first().fill('271');await checkText(p,'271px')})
tool('grid',async p=>{await p.locator('main input[type=range]').first().fill('5');await checkText(p,'repeat(5')})
tool('flexbox',async p=>{await p.locator('main select').first().selectOption('space-between');await checkText(p,'justify-content: space-between')})
tool('subnet',async p=>{await p.fill('main input:not([type=number])','192.0.2.3');await p.fill('main input[type=number]','24');await checkText(p,'192.0.2.255')})
tool('jwt-decoder',async p=>{const b=x=>Buffer.from(JSON.stringify(x)).toString('base64url');await p.fill('#jwt',b({alg:'HS256'})+'.'+b({sub:'Audit-user'})+'.fixture');await checkText(p,'Audit-user')})
tool('qr-code-generator',async p=>{await p.fill('#input','https://example.net/a');await btn(p,/Download PNG/).waitFor({timeout:4000})})
const pdf = async () => {const doc=await PDFDocument.create();doc.addPage().drawText('Audit fixture PDF');return {name:'fixture.pdf',mimeType:'application/pdf',buffer:Buffer.from(await doc.save())}}
tool('pdf-to-text', async p=>{await p.locator('#file-input').setInputFiles(await pdf());await result(p,'main textarea','Audit fixture PDF')})
tool('pdf-to-images', async p=>{await p.locator('#file-input').setInputFiles(await pdf());await btn(p,/Convert to Images/).click();await btn(p,/Download All/).waitFor({timeout:8000})})
tool('pdf-merger',async p=>{await p.locator('#pdf-input').setInputFiles([await pdf(),{...await pdf(),name:'another.pdf'}]);const event=p.waitForEvent('download',{timeout:8000});await btn(p,/Merge PDFs/).click();const d=await event;assert.match(d.suggestedFilename(),/\.pdf$/i)})
for (const [id,sel,name] of [['text-to-pdf','#text','Download PDF'],['markdown-to-pdf','#markdown','Download PDF']])
 tool(id,async p=>{await p.fill(sel,'# Audit example');const event=p.waitForEvent('download',{timeout:8000});await btn(p,new RegExp(name)).click();assert.match((await event).suggestedFilename(),/\.pdf$/i)})
for (const [id,why] of Object.entries({
 'image-to-text':'OCR requires a deterministic language-data fixture and worker environment.',
 'text-to-speech':'Audible system voice cannot be verified on a headless runner.',
 'heic-converter':'Existing separate regression covers HEIC; this UI matrix did not convert a HEIC fixture.',
})) exclusions['/tools/'+id]=why
const png = {name:'fixture.png',mimeType:'image/png', buffer:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC','base64')}
const data = {name:'sample.txt',mimeType:'text/plain',buffer:Buffer.from('abc')}
tool('file-format-info',async p=>{await p.locator('#file-input').setInputFiles(data);await checkText(p,'sample.txt');await checkText(p,'Text File Details');await btn(p,/Choose Another File/).click();await p.locator('#file-input').setInputFiles(png);await checkText(p,'PNG image file');await checkText(p,'1 × 1px')})
tool('file-checksum',async p=>{await p.locator('#file-input').setInputFiles(data);await btn(p,/Calculate Hashes/).click();await checkText(p,'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad')})
tool('image-to-base64',async p=>{await p.locator('#file-input').setInputFiles(png);await result(p,'main textarea','iVBORw0KGgo')})
tool('image-compressor',async p=>{await p.locator('#file-input').setInputFiles(png);await btn(p,/Download Image/).waitFor()})
tool('image-resizer',async p=>{await p.locator('#resize-input').setInputFiles(png);await btn(p,/Download Resized/).waitFor()})
tool('favicon',async p=>{await p.locator('#file-upload').setInputFiles(png);await btn(p,/Download All/).waitFor()})
tool('images-to-pdf',async p=>{await p.locator('#file-input').setInputFiles(png);const event=p.waitForEvent('download',{timeout:8000});await btn(p,/Download PDF/).click();assert.match((await event).suggestedFilename(),/\.pdf$/i)})
tool('photo-filters',async p=>{await p.locator('main input[type=file]').setInputFiles(png);await p.locator('main input[type=range]').first().fill('75');const event=p.waitForEvent('download',{timeout:8000});await btn(p,'Download').click();assert.match((await event).suggestedFilename(),/\.(png|jpe?g)$/i)})
tool('my-ip',async p=>{await btn(p,/Look up IP/).click();await checkText(p,'192.0.2.1')},{
  'https://api.ipify.org/': {json:{ip:'192.0.2.1'},headers:{'access-control-allow-origin':'*'}},
  'https://ipapi.co/192.0.2.1/json/': {json:{ip:'192.0.2.1',city:'Fixture City'},headers:{'access-control-allow-origin':'*'}},
})
tool('lorem-picsum',async p=>{await btn(p,/Load from Picsum/).click();await p.waitForFunction(()=>[...document.querySelectorAll('main img')].some(i=>i.complete&&i.naturalWidth===1))},{
  'https://picsum.photos/600/400': {contentType:'image/png',body:png.buffer},
})
tool('color-converter',async p=>{await p.fill('.hex-input','ff0000');await checkText(p,'rgb(255, 0, 0)')})
tool('percentage',async p=>{await p.locator('main input').nth(0).fill('25');await p.locator('main input').nth(1).fill('200');await result(p,'main .answer','50')})
tool('currency-converter',async p=>{await p.locator('main input').nth(0).fill('1.5');await p.locator('main input').nth(1).fill('200');await p.waitForFunction(()=>Number(document.querySelectorAll('main input')[2].value)===300)})
tool('loan-calculator',async p=>{await p.locator('main input').nth(0).fill('1200');await p.locator('main input').nth(1).fill('12');await p.locator('main input').nth(2).fill('1');await result(p,'main .amount','106.62')})
tool('tip-calculator',async p=>{await p.getByPlaceholder('0.00').fill('100');await p.getByPlaceholder('Custom').fill('15');await checkText(p,'115.00')})
tool('date-difference',async p=>{await p.fill('#startDate','2024-01-01');await p.fill('#endDate','2024-01-03');await checkText(p,'48')})
tool('days-counter',async p=>{await p.fill('#targetDate','2020-01-01');await checkText(p,'Years')})
tool('dice-roller',async p=>{await btn(p,/D6/).click();const roll=Number(await p.locator('.rolled-value').textContent());assert(roll>=1&&roll<=6)})
tool('decision-maker',async p=>{await p.fill('main textarea','Only option');await btn(p,/Decide For Me/).click();await result(p,'.winner-text','Only option')})
tool('case-converter',async p=>{await p.fill('#input','hello 𐐷 👋');await checkText(p,'HELLO 𐐏 👋')})
tool('unit-converter',async p=>{await p.locator('main input').first().fill('2');assert.ok(Math.abs(Number(await p.locator('main input').last().inputValue())-6.56168)<.001)})
tool('discord-timestamp',async p=>{await p.selectOption('#timezone',{label:'UTC'});await p.fill('#date','2024-01-01');await p.fill('#time','00:00');await checkText(p,'1704067200')})
convert('api-formatter','main textarea','{"status":"excellent"}','main pre','"status": "excellent"')
tool('key-code',async p=>{await p.keyboard.press('KeyK');await checkText(p,'KeyK')})
tool('chmod-calculator',async p=>{const el=p.locator('main input[type=checkbox]').first();const command=p.locator('.command-preview');const value=await command.textContent();const before=await el.isChecked();await el.setChecked(!before);assert.equal(await el.isChecked(),!before);assert.notEqual(await command.textContent(),value)})

tool('font-pairing',async p=>{
 const card=p.locator('.pair-card').first()
 assert.match(await card.locator('h2').getAttribute('style'), /Montserrat/i)
 assert.match(await card.locator('a').getAttribute('href'), /^https:\/\/fonts\.google\.com\//)
})
tool('device-info',async p=>{
 const expected=await p.evaluate(()=>screen.width+' x '+screen.height)
 await result(p,'.info-card .row',expected)
})
tool('piano',async p=>{
 await p.keyboard.down('a')
 await p.locator('.keys .key.active').waitFor()
 await p.keyboard.up('a')
 await p.locator('.keys .key.active').waitFor({state:'detached'})
})
const webm = Buffer.from('GkXfo59ChoEBQveBAULygQRC84EIQoKEd2VibUKHgQJChYECGFOAZwEAAAAAAAOEEU2bdLpNu4tTq4QVSalmU6yBoU27i1OrhBZUrmtTrIHWTbuMU6uEElTDZ1OsggEjTbuMU6uEHFO7a1OsggNu7AEAAAAAAABZAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAVSalmsCrXsYMPQkBNgIxMYXZmNjEuNy4xMDNXQYxMYXZmNjEuNy4xMDNEiYhAn0AAAAAAABZUrmvIrgEAAAAAAAA/14EBc8WI/kU3xibzCB2cgQAitZyDdW5kiIEAhoVWX1ZQOYOBASPjg4QF9eEA4JCwgSC6gSCagQJVsIRVuYEBElTDZ0B/c3OfY8CAZ8iZRaOHRU5DT0RFUkSHjExhdmY2MS43LjEwM3Nz2mPAi2PFiP5FN8Ym8wgdZ8ilRaOHRU5DT0RFUkSHmExhdmM2MS4xOS4xMDEgbGlidnB4LXZwOWfIoUWjiERVUkFUSU9ORIeTMDA6MDA6MDIuMDAwMDAwMDAwAB9DtnVBwOeBAKOsgQAAgIJJg0IAAfAB9gA4JBwYQgAAMGAAABDf//mmV/////plr/////2KYACjk4EAZACGAECSnABJQAADIAAAQ0Cjk4EAyACGAECSnABKwAADIAAAQ0Cjk4EBLACGAECSnABJwAADIAAAQ0Cjk4EBkACGAECSnABIoAADIAAAQ0Cjk4EB9ACGAECSnABHgAADIAAAQ0Cjk4ECWACGAECSnABG4AADIAAAQ0Cjk4ECvACGAECSnABGQAADIAAAQ0Cjk4EDIACGAECSnABFwAADIAAAQ0Cjk4EDhACGAECSnABFQAADIAAAQ0Cjk4ED6ACGAMCSnABBAAADIAAAQ0Cjk4EETACGAECSnABE4AADIAAAQ0Cjk4EEsACGAECSnABEYAADIAAAQ0Cjk4EFFACGAECSnABEAAADIAAAQ0Cjk4EFeACGAECSnABDoAADIAAAQ0Cjk4EF3ACGAECSnABDQAADIAAAQ0Cjk4EGQACGAECSnABDAAADIAAAQ0Cjk4EGpACGAECSnABCwAADIAAAQ0Cjk4EHCACGAECSnABCgAADIAAAQ0Cjk4EHbACGAECSnABCQAADIAAAQ0AcU7trkbuPs4EAt4r3gQHxggGo8IED','base64')
tool('video-to-gif',async p=>{
 await p.locator('#video-input').setInputFiles({name:'sample.webm',mimeType:'video/webm',buffer:webm})
 await p.locator('main input[type=number]').nth(2).fill('100')
 await p.locator('main input[type=number]').nth(3).fill('0.5')
 await btn(p,/Create GIF/).click()
 await p.locator('main img[alt="Generated GIF"]').waitFor({timeout:15000})
 assert.match(await p.getByRole('link',{name:'Download GIF'}).getAttribute('download'), /\.gif$/)
})

for (const [id,start,stop] of [['audio-recorder',/Record$/, /Stop$/],['screen-recorder',/Start Recording/,/Stop Recording/]]) {
 tool(id,async p=>{
  await btn(p,start).click()
  const stopButton=btn(p,stop)
  await stopButton.waitFor()
  await p.waitForTimeout(450) // Wait for recorded frames/chunks, not a local browser picker.
  await stopButton.click()
  const link=p.getByRole('link',{name:/Download/}).first()
  await link.waitFor()
  assert.match(await link.getAttribute('download'), /\.webm$/)
  const size=await link.evaluate(async a=>(await (await fetch(a.href)).blob()).size)
  assert(size>200)
 })
}
// A separate smoke-server.mjs run verifies full server actions in the same four configurations.
for (const [path, title, firstField] of [
  ['/media-downloader', /Universal Media Downloader/, '#media-url'],
  ['/server-media-converter', /Native FFmpeg Converter/, '#convert-input'],
  ['/network-inspector', /Network, DNS & TLS Inspector/, '#network-target'],
  ['/web-reader', /Web Page to Markdown/, '#reader-url'],
]) scenarios[path] = { run: async page => {
  await page.getByRole('heading', {name:title}).waitFor()
  await page.locator(firstField).waitFor()
} }
