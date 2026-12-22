# Bucktooth Beaver Games studio intro

A drop-in studio intro for any web game. Copy `studio-intro.js` into the game; the beaver picture is built in, so it needs nothing else.

```html
<body>
  <script src="studio-intro.js"></script>
```

```js
await StudioIntro.entered;   // the entrance has finished: start heavy loading now
await StudioIntro.finished;  // the intro has gone, or was skipped
```

It lasts about four seconds, and any key or click skips it. Change it with attributes on the tag: `data-name`, `data-hold` (milliseconds) and `data-skip`.

For the exact lettering, load Alegreya Sans 700 from Google Fonts; otherwise it falls back to a similar font.
`index.html` is a preview. For Godot, Unity or Unreal, use `beaver.png` (transparent) and `studio-logo.png` (round badge) and rebuild the timing: badge pops 0-0.55 s, beaver rises 0.38-1.13 s, name 0.95-1.45 s, blinks at 1.3, 1.58 and 2.75 s, nod 2.35-2.85 s, fade at 3.9 s.
