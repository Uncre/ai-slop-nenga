import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

function build(t, site) {
  const cwd = mkdtempSync(join(tmpdir(), 'nenga-test-'))
  t.after(() => rmSync(cwd, { recursive: true, force: true }))
  const result = spawnSync(process.execPath, [fileURLToPath(new URL('./build.mjs', import.meta.url))], {
    cwd, env: { ...process.env, SITE_URL: site }, encoding: 'utf8'
  })
  return { ...result, dir: join(cwd, 'dist') }
}

test('emit absolute social URLs and copy original image', t => {
  for (const site of ['https://one.invalid', 'https://two.invalid/']) {
    const { status, stderr, dir } = build(t, site)
    assert.equal(status, 0, stderr)
    const html = readFileSync(join(dir, 'index.html'), 'utf8')
    const base = new URL(site).href
    assert.ok(html.includes('property="og:url" content="' + base + '"'))
    for (const key of ['og:image', 'twitter:image']) {
      assert.ok(html.includes('"' + key + '" content="' + base + 'og.png"'))
    }
    assert.deepEqual(readFileSync(join(dir, 'og.png')), readFileSync(new URL('./docs/og.png', import.meta.url)))
  }
})

test('reject missing or unsafe origins before writing output', t => {
  for (const site of ['', 'http://x.invalid', 'https://u@x.invalid', 'https://x.invalid/path',
    'https://x.invalid?q', 'https://x.invalid#top', 'https://x.invalid"']) {
    const { status, stderr, dir } = build(t, site)
    assert.notEqual(status, 0)
    assert.match(stderr, /SITE_URL/)
    assert.equal(existsSync(dir), false)
  }
})
