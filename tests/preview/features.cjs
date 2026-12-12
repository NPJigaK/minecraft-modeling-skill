const assert = require('node:assert/strict')

function brightening(image, floor, offset) {
  return Math.max(0,
    image.data[offset] - floor.data[offset],
    image.data[offset + 1] - floor.data[offset + 1],
    image.data[offset + 2] - floor.data[offset + 2])
}

function hasConnectedImpact(onset, floor) {
  // Flood individual bright components near the impact at (478, 259).
  const radius = 35
  const core = 8
  const size = 2 * radius + 1
  const mask = new Uint8Array(size * size)
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      const offset = ((259 - radius + y) * onset.width + 478 - radius + x) * 4
      mask[y * size + x] = brightening(onset, floor, offset) > 20
    }
  }

  for (let y = radius - core; y <= radius + core; y++) {
    for (let x = radius - core; x <= radius + core; x++) {
      const seed = y * size + x
      if (!mask[seed]) continue
      mask[seed] = 0
      const pending = [seed]
      const edges = new Set()
      while (pending.length) {
        const pixel = pending.pop()
        const col = pixel % size
        const row = Math.floor(pixel / size)
        if (col === 0) edges.add('left')
        if (col === size - 1) edges.add('right')
        if (row === 0) edges.add('top')
        if (row === size - 1) edges.add('bottom')
        if (edges.size === 4) return true

        for (let iy = Math.max(0, row - 1); iy <= Math.min(size - 1, row + 1); iy++) {
          for (let ix = Math.max(0, col - 1); ix <= Math.min(size - 1, col + 1); ix++) {
            const next = iy * size + ix
            if (!mask[next]) continue
            mask[next] = 0
            pending.push(next)
          }
        }
      }
    }
  }
  return false
}

function spreadPatch(spread, floor, cx, cy) {
  let unchanged = 0
  let light = 0
  for (let y = cy - 6; y < cy + 6; y++) {
    for (let x = cx - 6; x < cx + 6; x++) {
      const offset = (y * spread.width + x) * 4
      if (spread.data.readUInt32LE(offset) === floor.data.readUInt32LE(offset)) unchanged++
      light += brightening(spread, floor, offset)
    }
  }
  return { unchanged: unchanged / 144, brightness: light / 144 }
}

function lightSummary(image, floor) {
  let total = 0
  let brightest = 0
  for (let offset = 0; offset < image.data.length; offset += 4) {
    const light = brightening(image, floor, offset)
    total += light
    brightest = Math.max(brightest, light)
  }
  return { total, brightest }
}

function checkFeatures({ onset, spread, fade, floor }) {
  assert.ok(hasConnectedImpact(onset, floor), 'Onset needs a connected impact point')

  // These exposed floor patches sit between the large white spread sectors.
  for (const [x, y] of [[553, 52], [258, 259], [368, 450]]) {
    assert.ok(spreadPatch(spread, floor, x, y).unchanged >= 0.9,
      'Spread should leave a floor gap around (' + x + ', ' + y + ')')
  }
  for (const [x, y] of [[309, 118], [646, 118], [271, 334]]) {
    assert.ok(spreadPatch(spread, floor, x, y).brightness >= 60,
      'Spread should have a bright streak around (' + x + ', ' + y + ')')
  }

  const full = lightSummary(spread, floor)
  const late = lightSummary(fade, floor)
  assert.ok(late.total > 0, 'Fade should still have faint streaks')
  assert.ok(late.total < full.total / 20 && late.brightest <= 20,
    'Fade should have less than 5% of the spread brightness and no bright remnants')
}

module.exports = { checkFeatures }
