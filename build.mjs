import { mkdir, readFile, writeFile, copyFile } from 'node:fs/promises'

const value = process.env.SITE_URL?.trim()
if (!value || /["<>%&]/.test(value) || !/^https:\/\/[^\s/?#@\\]+\/?$/i.test(value) || !URL.canParse(value)) {
  throw new Error('SITE_URL must be an HTTPS origin without credentials, path, query or fragment')
}
const { origin } = new URL(value)
let html = await readFile(new URL('./docs/index.html', import.meta.url), 'utf8')
for (const [attribute, key, path] of [
  ['property', 'og:url', '/'],
  ['property', 'og:image', '/og.png'],
  ['name', 'twitter:image', '/og.png'],
]) {
  const tag = '<meta ' + attribute + '="' + key + '" content="'
  const parts = html.split(tag + path + '">')
  if (parts.length !== 2) throw new Error('Expected one source tag for ' + key)
  html = parts.join(tag + origin + path + '">')
}

await mkdir('dist', { recursive: true })
await copyFile(new URL('./docs/og.png', import.meta.url), 'dist/og.png')
await writeFile('dist/index.html', html)
