// Run after Vite emits dist/. All hash routes share the same HTTP document.
void import('node:fs/promises')
  .then(async ({ access, copyFile, writeFile }) => {
    await access('dist/index.html')
    await copyFile('LICENSE', 'dist/LICENSE.txt')
    const origin = new URL(
      process.env.SITE_URL || 'http://localhost:8080/',
    )
    if (
      !['https:', 'http:'].includes(origin.protocol) ||
      origin.search ||
      origin.hash ||
      origin.username ||
      origin.password ||
      !origin.pathname.endsWith('/')
    ) {
      throw new Error(
        'Expected an HTTP(S) base URL ending in / without credentials, query or hash',
      )
    }
    const url = origin.href
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
    const sitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>${url}</loc></url>
</urlset>
`
    await writeFile('dist/sitemap.xml', sitemap)
    await writeFile(
      'dist/robots.txt',
      'User-agent: *\nAllow: /\n\nSitemap: ' + origin.href + 'sitemap.xml\n',
    )
  })
  .catch((error) => {
    console.error(error)
    process.exitCode = 1
  })
