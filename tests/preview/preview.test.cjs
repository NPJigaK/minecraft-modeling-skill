const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const { test } = require('node:test')
const { pathToFileURL } = require('node:url')
const { chromium, firefox } = require('playwright')
const { PNG } = require('pngjs')
const { checkFeatures } = require('./features.cjs')

const example = join(__dirname, '../../assets/examples/rx78-hammer-shockwave')
const captureViewport = { width: 960, height: 529 }
const controlsViewport = { width: 1024, height: 720 }
const chromiumOptions = { channel: 'chromium', args: ['--disable-gpu'] }
const baselineFrames = [
  {
    time: 20,
    captureDigest: '193e30a2447902fcf6c0cbe91bf84f44af31a7f50fbf4245f1713e5bda789689',
    panelDigest: 'b50b82dc63700359f43ef299eb1ce84d1e4517e06599ca7642527d8976bb3cef',
  },
  {
    time: 154,
    captureDigest: 'a1d03e0d203e0c99bed26af56471d87127abdf31910fe2851ff6abf74d5c3fe2',
    panelDigest: '628869d01ad93d83423da5b8ec6eaa5fd59f4a03044c4e0bdbd62b379124ab53',
  },
  {
    time: 321,
    captureDigest: '23cc31f17ee6ed5e071e2cb5a3b256e24f7f0756e717a054043d238581921fc3',
    panelDigest: '026f859f1462f635db87bfc1c6bd1952938671bbe0a2033a2d4936aed21b8b39',
  },
]

async function openPreview(browser, viewport, query = {}) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: 1, locale: 'en-US' })
  page.setDefaultTimeout(5000)
  const url = pathToFileURL(join(example, 'preview.html'))
  url.search = new URLSearchParams(query).toString()
  await page.goto(url.href)
  await page.locator('#stage[data-ready="true"]').waitFor()
  for (const [id, value] of [['angle', '0'], ['length', '100'], ['life', '100']]) {
    assert.equal(await page.locator('#' + id).inputValue(), value, 'Default ' + id)
  }
  return page
}

async function withBrowser(testContext, engine, options) {
  const browser = await engine.launch(options)
  testContext.after(() => browser.close())
  return browser
}

function pixelDigest({ width, height, data }) {
  assert.equal(data.length, width * height * 4)
  return createHash('sha256').update(data).digest('hex')
}

function assertSamePixels(actual, expected, message) {
  assert.equal(actual.data.length, expected.data.length, message)
  assert.equal(pixelDigest(actual), pixelDigest(expected), message)
}

test('Chromium matches the original captures and saved preview panels exactly', async t => {
  const board = PNG.sync.read(readFileSync(join(example, 'preview.png')))
  assert.deepEqual([board.width, board.height], [1456, 324], 'Saved preview dimensions')
  const browser = await withBrowser(t, chromium, chromiumOptions)
  for (const [column, { time, captureDigest, panelDigest }] of baselineFrames.entries()) {
    await t.test(`${time} ms`, async frame => {
      const page = await openPreview(browser, captureViewport, { frame: '1', t: time })
      frame.after(() => page.close())
      const capture = PNG.sync.read(await page.locator('#stage').screenshot())
      assert.deepEqual([capture.width, capture.height], [captureViewport.width, captureViewport.height])

      const panel = new PNG({ width: 472, height: 260 })
      PNG.bitblt(board, panel, 12 + 480 * column, 52, panel.width, panel.height, 0, 0)
      assert.deepEqual({
        captureDigest: pixelDigest(capture),
        panelDigest: pixelDigest(panel),
      }, { captureDigest, panelDigest })
    })
  }
})

async function checkControls(page) {
  const stage = page.locator('#stage')
  const button = name => page.getByRole('button', { name, exact: true })
  const floorToggle = button('Floor only')
  const timeline = page.getByRole('slider', { name: 'Time' })
  const readout = page.locator('#readout')
  const floorAsset = PNG.sync.read(readFileSync(join(example, 'floor.png')))

  async function capture() {
    const shot = PNG.sync.read(await stage.screenshot())
    assert.deepEqual([shot.width, shot.height], [floorAsset.width, floorAsset.height])
    return shot
  }

  async function checkPreset(name, time) {
    assert.equal(await timeline.inputValue(), String(time))
    assert.equal(await readout.textContent(), time + ' ms')
    assert.equal(await button(name).getAttribute('aria-pressed'), 'true')
    assert.equal(await floorToggle.getAttribute('aria-pressed'), 'false')
  }

  await checkPreset('Spread', 154)
  const spread = await capture()
  await floorToggle.click()
  assert.equal(await floorToggle.getAttribute('aria-pressed'), 'true')
  assert.equal(await button('Spread').getAttribute('aria-pressed'), 'false')
  assert.equal(await timeline.inputValue(), '154')
  const floor = await capture()
  assertSamePixels(floor, floorAsset, 'Floor only should show the original floor')

  await floorToggle.click()
  await checkPreset('Spread', 154)
  assertSamePixels(await capture(), spread, 'Turning Floor only off should restore Spread')

  await button('Onset').click()
  await checkPreset('Onset', 20)
  const onset = await capture()
  await button('Fade').click()
  await checkPreset('Fade', 321)
  const fade = await capture()

  await floorToggle.click()
  await button('Play').click()
  await page.getByText('400 ms', { exact: true }).waitFor()
  await button('Play').waitFor()
  assert.equal(await timeline.inputValue(), '400')
  assert.equal(await floorToggle.getAttribute('aria-pressed'), 'false')
  assertSamePixels(await capture(), floor, 'The natural playback endpoint should show bare floor')

  return { onset, spread, fade, floor }
}

test('Chromium toggles Floor only and plays to the natural end', async t => {
  const browser = await withBrowser(t, chromium, chromiumOptions)
  await checkControls(await openPreview(browser, controlsViewport))
})

test('Firefox preserves the controls, connected onset, spread gaps and fade', async t => {
  const browser = await withBrowser(t, firefox)
  checkFeatures(await checkControls(await openPreview(browser, controlsViewport)))
})
