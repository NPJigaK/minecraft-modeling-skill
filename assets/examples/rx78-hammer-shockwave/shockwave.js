/* Editable RX-78 hammer / Skin 08 / metal floor air study.
   The six brush shapes are in air-streaks.png. Each texture strip points right.
   The screen origin is at the top left. Angles below increase clockwise.
   Distances are preview pixels at 960 × 529. Curve times are editable.
   These are authored values for this view, not reconstructed UE transforms. */
window.shockwave = {
  canvas: [960, 529],
  center: [478, 259],
  texture: {file: "air-streaks.png", cellWidth: 96, cellHeight: 24},
  floor: "floor.png",
  seed: 7808, // Only selects the reflection of the painted strip.
  pixelSize: 2,
  endTime: 400,
  // Time in ms / fraction of final travel. The head rushes out at impact,
  // the tail follows, and the strip stretches between them.
  stretch: [[0, 0], [7, 0.17], [20, 0.37], [50, 0.55], [95, 0.82],
            [154, 1], [245, 1.12], [400, 1.23]],
  tailTravel: [[0, 0], [20, 0.14], [75, 0.52], [154, 0.82], [400, 1]],
  // Width and opacity vary with each stroke's own normalized lifetime.
  width: [[0, 0.50], [0.08, 0.94], [0.18, 1], [0.49, 0.92],
          [0.72, 0.63], [0.86, 0.34], [1, 0]],
  fade: [[0, 0.84], [0.05, 1], [0.49, 1], [0.63, 0.74],
         [0.76, 0.37], [0.86, 0.11], [0.94, 0.025], [1, 0]],
  // One row = one outward stroke, back to front. Overlapping brushes make
  // the wide sectors. Space between those sectors deliberately stays clear.
  // Columns: angle°, length, width, root radius, sideways offset, tail travel,
  // lifetime in ms, brush row (0–5), opacity.
  strokes: [
    [-156, 286,  85, 62,  -5, 32, 175, 3, 0.68],
    [-122, 278,  68, 61,   3, 45, 232, 3, 0.74],
    [ -84, 339, 133, 115,-15, 22, 166, 5, 0.92],
    [ -62, 325,  64, 40,  12, 57, 230, 3, 0.78],
    [ -21, 273,  55, 46,  15, 36, 186, 5, 0.73],
    [  24, 424,  96, 57,  10, 52, 235, 0, 0.83],
    [  40, 389,  98, 56,  -3, 49, 257, 3, 0.72],
    [  73, 224,  46, 12,  -7, 22, 175, 5, 0.75],
    [ 103, 278,  35,  5,   2,  7, 240, 3, 0.76],
    [ 139, 304,  60, 45, -12, 49, 196, 5, 0.76],
    [ 169, 337,  81, 55,  -7, 68, 197, 3, 0.77],
    [-172, 246,  63, 55,  17, 30, 201, 0, 0.77],
    [-146, 508, 189, 52,  15, 53, 337, 2, 0.97],
    [-138, 454, 113, 48,  -7, 48, 263, 3, 0.94],
    [-107, 322,  42, 20,  -5, 31, 281, 1, 0.89],
    [ -93, 375,  46, -4,   1,  5, 374, 1, 0.91],
    [ -56, 392,  88, 71,   9, 58, 244, 2, 0.93],
    [ -37, 571, 253, 63,  -6, 70, 363, 4, 0.96],
    [ -31, 470, 127, 57,   8, 75, 306, 0, 0.91],
    [ -10, 250,  36, -3,  -2,  7, 216, 1, 0.85],
    [   5, 569, 151, 55,  13, 45, 352, 4, 0.94],
    [  10, 492, 132, 65,  10, 54, 291, 0, 0.92],
    [  31, 505, 100, 60,  13, 78, 318, 2, 0.89],
    [  49, 381,  74, 57,  -8, 52, 262, 5, 0.87],
    [  63, 283,  46, -3,  -1,  8, 208, 1, 0.84],
    [ 112, 386,  83, 57, -15, 66, 274, 0, 0.80],
    [ 124, 332,  43, -5,   3,  7, 230, 1, 0.90],
    [ 148, 409,  74, 42,  -3, 65, 267, 3, 0.87],
    [ 161, 562, 180, 58,  -5, 73, 340, 2, 0.95],
    [ 165, 475, 108, 62,   9, 60, 281, 0, 0.92],
    [-160, 304,  45, -2,  -1,  4, 239, 1, 0.88],
    [-128, 382,  72, 36,  -6, 26, 291, 1, 0.92],
  ],
};
