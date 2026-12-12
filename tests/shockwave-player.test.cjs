"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const vm = require("node:vm");

const player = fs.readFileSync(
  path.join(__dirname, "../assets/examples/rx78-hammer-shockwave/player.js"),
  "utf8",
);

async function setup() {
  const context = {
    drawImage() {},
    setTransform() {},
    clearRect() {},
  };
  const elements = new Map();
  const element = id => {
    if (!elements.has(id)) {
      elements.set(id, {
        dataset: {},
        getContext: () => context,
        setAttribute() {},
        value: { angle: 0, length: 100, life: 100 }[id],
      });
    }
    return elements.get(id);
  };
  const frames = new Map();
  let frameId = 0;
  let time = 0;
  vm.runInNewContext(player, {
    window: {
      shockwave: {
        canvas: [16, 16], pixelSize: 1, endTime: 100,
        stretch: [[0, 1]], tailTravel: [[0, 0]], strokes: [],
        texture: { file: "atlas.png" }, floor: "floor.png",
      },
    },
    document: {
      getElementById: element,
      createElement: () => element("layer"),
      querySelectorAll: () => [],
    },
    location: { search: "?t=0" },
    navigator: { language: "en" },
    Image: class {
      set src(_) { queueMicrotask(() => this.onload()); }
    },
    URLSearchParams,
    performance: { now: () => time },
    requestAnimationFrame(callback) {
      frames.set(++frameId, callback);
      return frameId;
    },
    cancelAnimationFrame(id) { frames.delete(id); },
  });
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(element("stage").dataset.ready, "true");
  return {
    frames,
    play: element("play"),
    timeline: element("time"),
    advance(now) {
      time = now;
      for (const id of [...frames.keys()]) {
        const callback = frames.get(id);
        frames.delete(id);
        callback?.(now);
      }
    },
  };
}

test("rapid restart and scrubbing leave only one playback loop", async () => {
  const { play, timeline, frames, advance } = await setup();
  play.onclick();
  play.onclick();
  play.onclick();
  advance(20);
  assert.equal(frames.size, 1, "rapid restart must not duplicate the frame loop");
  assert.equal(+timeline.value, 20);

  timeline.value = 42;
  timeline.oninput();
  assert.equal(play.textContent, "Play");
  advance(30);
  assert.equal(frames.size, 0);
  assert.equal(+timeline.value, 42);

  play.onclick();
  advance(50);
  assert.equal(frames.size, 1);
  assert.equal(+timeline.value, 20);
});

test("playback reaches its endpoint and starts again from zero", async () => {
  const { play, timeline, frames, advance } = await setup();
  play.onclick();
  advance(100);
  assert.equal(+timeline.value, 100);
  assert.equal(play.textContent, "Play");
  assert.equal(frames.size, 0);

  play.onclick();
  assert.equal(+timeline.value, 0);
  assert.equal(play.textContent, "Stop");
  assert.equal(frames.size, 1);
  advance(200);
  assert.equal(+timeline.value, 100);
  assert.equal(frames.size, 0);
});
