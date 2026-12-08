# RX-78-2 white shockwave

[日本語](README.ja.md)

Astra recreated the white streaks from a Hyper Hammer impact on a metal floor in *Gundam Evolution* (skin 08). The same burst is shown at 20, 154 and 321 ms. A few narrow strokes meet at the impact point. The broad strokes leave gaps where the floor tiles show through.

![The white streaks at onset, spread and fade on the same tiled floor](preview.png)

Open [preview.html](preview.html) in a browser from the local checkout. Click **Play** to see the burst at speed, or select **Spread** and toggle **Floor only** to check the gaps. **Adjust strokes** lets you try a direction, stretch or fade duration. Reloading restores the saved values.

| To change | Edit |
| --- | --- |
| The outline or transparency of a streak | Paint [air-streaks.png](air-streaks.png). Each of the six rows is 96 × 24 pixels and points to the right. The optional [paint.py](paint.py) redraws both PNGs when run with Pillow. |
| An individual streak's direction, reach or lifetime | Change the corresponding row in `strokes` in [shockwave.js](shockwave.js). Angles increase clockwise on screen. Lifetimes are in milliseconds. |
| How streaks grow and disappear | Edit `stretch` for length over time, `width` for thickness and `fade` for opacity. The last two use a fraction of each streak's lifetime. Reload the preview after saving. |

The timing and spread were judged against three frames from the same original impact. The original frames also contain a warm flash, sparks and debris. This editable example renders the white streaks on a newly drawn floor. The individual stroke positions and curves are artistic choices for this view. The Chromium setup used to capture the preview reproduced all three frames pixel for pixel. A second check in Chrome showed small differences in pixel values. In-game rendering is untested.
