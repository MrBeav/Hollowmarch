# Hollowmarch

A first-person dungeon crawler for PC. Explore generated crypts by torchlight, hunt each floor's Keybearer, unlock the great door and face Orrun, the Horned Warden.

It runs in the browser on [Three.js](https://threejs.org) (WebGL 2). Every texture, model and sound is generated in code, so there are no asset files.

## Run it

You need [Node.js](https://nodejs.org) 18 or later, and an internet connection because Three.js loads from a CDN.

```
npm start
```

Then open http://localhost:5173 in Chrome or Edge with hardware acceleration on. There is nothing to install or build.

## Controls

| Input | Action |
|---|---|
| W A S D | Move |
| Shift / Space | Run / dodge |
| Left mouse | Swing; hold for a heavy blow |
| Right mouse | Block; time it late to parry |
| F / Q / E | Firebolt / potion / interact |
| P or Esc | Pause |

Gamepads work too.

## Code

| File | What it does |
|---|---|
| `game/index.html` | Page, menus and HUD |
| `game/main.js` | Game loop, player, combat, enemy AI, loot, quality presets |
| `game/world.js` | Dungeon generator, architecture, props and baked lighting |
| `game/actors.js` | Enemy models, stats and animation, first-person arms |
| `game/textures.js` | Texture generator, up to 4096×4096 |
| `game/materials.js` | Surface shader: parallax, puddles, torch shadows |
| `game/post.js` | Fog, ambient occlusion, reflections, bloom and colour |
| `game/fx.js` | Flames, dust, particles and sound |

Quality presets are the `Q` table near the top of `main.js`. Enemy stats are `KINDS` in `actors.js`, and floor themes are `THEMES` in `world.js`.

## Test

A bot clears three floors with boosted health, then checks that 40 random dungeons can be completed.

```
npm install
pip install playwright && playwright install chromium
npm test
```
