# Patterns index

Choose by scroll moment and shape. Subject matter matters least.

| Pattern | Scroll moment | Needs | Load-bearing |
| --- | --- | --- | --- |
| frame-film | A film played by the scrollbar, cards on the holds | 60 to 480 frames, landscape and portrait cuts | Preload window, speed ramp, hold beats |
| layered-stage | Layers part to reveal a scene behind | 4 to 6 transparent layers, one backdrop | Layer order, parting distances, final reveal hold |
| self-drawing-route | A route, line or signature draws itself | One SVG path with a measured length | Path length, dash offset tied to progress |
| camera-dive | One camera move through a scene | Three.js scene or a scaled layered still | Single camera path, no cuts, easing at both ends |
| sideways-reel | A reel slides past while the page pins | 4 to 8 cards, one pinned stage | Pin length equals reel travel, end hold |
| type-split | Giant type splits around a film or product | One film or image, two type lines | Type stays readable at every checkpoint |
| video-hero | A film hero with copy anchored in one corner | One muted loop, poster frame | Poster first, copy contrast, reduced motion fallback |
| mesh-footer | A living gradient contact footer | WebGL2 or a CSS gradient fallback | Fallback when WebGL is absent |

## The single scroll loop

Every pattern drives from one loop. Two loops fight, and the fight looks like jitter.

```js
let progress = 0;
function onScroll() {
  const max = document.documentElement.scrollHeight - innerHeight;
  progress = max > 0 ? Math.min(1, Math.max(0, scrollY / max)) : 0;
}
addEventListener('scroll', onScroll, { passive: true });
function tick() {
  render(progress);
  requestAnimationFrame(tick);
}
onScroll(); tick();
```

For a pinned stage, measure progress inside the stage instead of the whole page:

```js
function stageProgress(el) {
  const r = el.getBoundingClientRect();
  const total = el.offsetHeight - innerHeight;
  return total > 0 ? Math.min(1, Math.max(0, -r.top / total)) : 0;
}
```

## Frame film

Map progress to a frame index with holds, so cards get reading time.

```js
const beats = [ [0.00, 0.30, 0, 140], [0.30, 0.45, 140, 140], [0.45, 0.80, 140, 380], [0.80, 1.00, 380, 479] ];
function frameAt(p) {
  for (const [a, b, f0, f1] of beats) {
    if (p >= a && p <= b) return Math.round(f0 + (f1 - f0) * ((p - a) / (b - a || 1)));
  }
  return 479;
}
```

Preload frames in a window around the current index, never all at once on a phone. Draw to canvas, keep the last good frame if the next has not loaded.

## Layered stage

Each layer moves at its own rate and parts on its own window. The reveal is a hold, not a passing frame.

```js
const layers = [ { el, from: 0, to: -40, part: [0.1, 0.5] }, { el2, from: 0, to: 40, part: [0.2, 0.6] } ];
function render(p) {
  for (const l of layers) {
    const t = Math.min(1, Math.max(0, (p - l.part[0]) / (l.part[1] - l.part[0])));
    l.el.style.transform = `translateX(${l.from + (l.to - l.from) * t}vw)`;
  }
}
```

## Self-drawing route

```js
const path = document.querySelector('path.route');
const len = path.getTotalLength();
path.style.strokeDasharray = len;
function render(p) { path.style.strokeDashoffset = len * (1 - p); }
```

Put markers on the route at fixed progress values and fade each in as progress passes it.

## Sideways reel

Pin the stage for a scroll length equal to the reel travel. Translate the track by progress times travel. Add an end hold of about 10 percent so the last card can be read.

## Reduced motion

Every pattern checks `prefers-reduced-motion` and renders the final state as a still. A scroll film that cannot be paused is a barrier, not a feature.
