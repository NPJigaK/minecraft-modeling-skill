# Shockwave preview checks

From this directory on Ubuntu 24.04, use Node.js 24.

```sh
npm ci
npm exec -- playwright install --with-deps chromium firefox
npm test
```

Omit `--with-deps` if the browser system libraries are already installed. Playwright runs the local HTML in isolated headless browser contexts.

Playwright 1.59.1 pins Chromium 147.0.7727.15 and Firefox 148.0.2. The controls use a 1024 × 720 viewport to keep the visible canvas at its native size.

Both browsers wait for `data-ready` at the default stroke settings and check the Floor only toggle and the natural 400 ms playback endpoint. Firefox also measures a connected region near the impact, clear floor patches between white sectors at full spread, and faint remaining streaks at fade. Captures stay in memory.

## Chromium baseline

The baseline records SHA-256 hashes of the decoded RGBA pixels in the original 960 × 529 captures and the corresponding panels in [the saved preview](../../assets/examples/rx78-hammer-shockwave/preview.png). The saved panels matched the original captures exactly after Lanczos resizing to 472 × 260. Keeping both hashes verifies the full-size browser output and the saved panels.

For a deliberate visual change, capture `#stage` at `?frame=1&t=20`, `?frame=1&t=154` and `?frame=1&t=321` with the pinned headless Chromium, a 960 × 529 viewport, device scale 1 and `--disable-gpu`. Wait for `data-ready` at each time. Resize the frames to 472 × 260 with Lanczos and place them in the 1456 × 324 preview at horizontal offsets 12, 492 and 972 and vertical offset 52.

Review the new captures and saved preview before updating the baseline. Run `npm test` to get the actual `captureDigest` and `panelDigest` for each changed time and update those values in [preview.test.cjs](preview.test.cjs). Run `npm test` again to verify both browsers.
