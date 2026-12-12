"use strict";
const fx = window.shockwave;
const element = id => document.getElementById(id);
const stage = element("stage");
const view = stage.getContext("2d");
const layer = document.createElement("canvas");
layer.width = Math.ceil(fx.canvas[0] / fx.pixelSize);
layer.height = Math.ceil(fx.canvas[1] / fx.pixelSize);
const air = layer.getContext("2d");
const query = new URLSearchParams(location.search);
const timeline = element("time");
const angle = element("angle");
const lengthScale = element("length");
const duration = element("life");
const floorToggle = element("floor");
const play = element("play");
const ja = (query.get("lang") || navigator.language).toLowerCase().startsWith("ja");
const words = ja
  ? {play: "再生", stop: "停止", loadError: "画像を開けませんでした "}
  : {play: "Play", stop: "Stop", loadError: "Could not open image "};
if (ja) {
  const labels = {
    heading: "ハイパー・ハンマーの白い衝撃波", onset: "出始め", spread: "広がり",
    fade: "消え際", floor: "床のみ", adjust: "筋の調整", direction: "向き",
    reach: "伸び", lifetime: "消えるまでの時間",
  };
  document.documentElement.lang = "ja";
  document.title = "RX-78 ハイパー・ハンマー ｜ 白い衝撃波";
  document.querySelectorAll("[data-text]").forEach(node => node.textContent = labels[node.dataset.text]);
  document.querySelector(".controls").setAttribute("aria-label", "再生コントロール");
  stage.setAttribute("aria-label", "金属ブロック床の白い衝撃波");
  timeline.setAttribute("aria-label", "時刻");
}
play.textContent = words.play;
let floorOnly = query.get("floor") === "1";
let playing = false;
let startTime = 0;
let pendingFrame = null;
let atlas, floor;

if (query.get("frame") === "1") document.body.classList.add("frame");
timeline.max = fx.endTime;
timeline.value = query.get("t") || "154";

function sample(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [time, value] = keys[i];
    if (t <= time) {
      const [prevTime, prevValue] = keys[i - 1];
      return prevValue + (value - prevValue) * (t - prevTime) / (time - prevTime);
    }
  }
  return keys[keys.length - 1][1];
}

function loadImage(path) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(words.loadError + path));
    img.src = path;
  });
}

function render(time) {
  view.drawImage(floor, 0, 0);
  air.setTransform(1, 0, 0, 1, 0, 0);
  air.clearRect(0, 0, layer.width, layer.height);
  air.imageSmoothingEnabled = false;
  const d = fx.pixelSize;
  const rotation = +angle.value;
  const lengthFactor = +lengthScale.value / 100;
  const lifeFactor = +duration.value / 100;
  const reach = sample(fx.stretch, time) * lengthFactor;
  const travel = sample(fx.tailTravel, time);

  if (!floorOnly && time > 0) fx.strokes.forEach((stroke, i) => {
    const [degrees, len, width, radius, offset, drift, life, brush, opacity] = stroke;
    const age = time / (life * lifeFactor);
    if (age >= 1) return;
    const theta = (degrees + rotation) * Math.PI / 180;
    const co = Math.cos(theta), si = Math.sin(theta);
    const base = radius + travel * drift;
    const [cx, cy] = fx.center;
    const x = cx + co * base - si * offset;
    const y = cy + si * base + co * offset;
    const w = width * sample(fx.width, age);
    const flip = (Math.imul(i + fx.seed, 1597334677) >>> 29) & 1 ? -1 : 1;
    air.setTransform(co / d, si / d, -si * flip / d, co * flip / d, x / d, y / d);
    air.globalAlpha = sample(fx.fade, age) * opacity;
    air.drawImage(atlas, 0, brush * fx.texture.cellHeight,
      fx.texture.cellWidth, fx.texture.cellHeight, 0, -w / 2, len * reach, w);
  });
  view.imageSmoothingEnabled = false;
  view.drawImage(layer, 0, 0, layer.width * d, layer.height * d);
  element("readout").textContent = Math.round(time) + " ms";
  element("angleValue").textContent = rotation + "°";
  element("lengthValue").textContent = lengthScale.value + "%";
  element("lifeValue").textContent = duration.value + "%";
  floorToggle.setAttribute("aria-pressed", String(floorOnly));
  document.querySelectorAll("[data-time]").forEach(button =>
    button.setAttribute("aria-pressed", String(!floorOnly && time === +button.dataset.time)));
}

function stop() {
  if (pendingFrame !== null) {
    cancelAnimationFrame(pendingFrame);
    pendingFrame = null;
  }
  playing = false;
  play.textContent = words.play;
}

function tick(now) {
  pendingFrame = null;
  if (!playing) return;
  const t = Math.min(+timeline.max, now - startTime);
  timeline.value = Math.round(t);
  render(t);
  if (t >= +timeline.max) stop();
  else pendingFrame = requestAnimationFrame(tick);
}

async function start() {
  [atlas, floor] = await Promise.all([loadImage(fx.texture.file), loadImage(fx.floor)]);
  play.onclick = () => {
    if (playing) { stop(); return; }
    playing = true;
    floorOnly = false;
    play.textContent = words.stop;
    startTime = performance.now();
    tick(startTime);
  };
  timeline.oninput = () => { stop(); render(+timeline.value); };
  document.querySelectorAll("[data-time]").forEach(button => {
    button.onclick = () => {
      stop();
      floorOnly = false;
      timeline.value = button.dataset.time;
      render(+timeline.value);
    };
  });
  floorToggle.onclick = () => { stop(); floorOnly = !floorOnly; render(+timeline.value); };
  for (const slider of [angle, lengthScale, duration]) {
    slider.oninput = () => {
      timeline.max = Math.max(fx.endTime, Math.ceil(fx.endTime * +duration.value / 100));
      render(+timeline.value);
    };
  }
  render(+timeline.value);
  stage.dataset.ready = "true";
}

start().catch(error => {
  element("status").hidden = false;
  element("status").textContent = error.message;
});
