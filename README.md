# Hollowmarch

<img src="game/studio-logo.png" alt="Bucktooth Beaver Games logo" width="96">

Created by **Bucktooth Beaver Games**

A first-person dungeon crawler for PC. Explore generated crypts by torchlight, hunt each floor's Keybearer, unlock the great door and face Orrun, the Horned Warden.

## [Play it now](https://mrbeav.github.io/Hollowmarch/)

Open the link in Chrome or Edge on a PC with a graphics card, and click **Enter the dungeon**. There is nothing to install. Your run is saved in that browser at the start of each floor.

- **Quality:** Settings has Low, Medium, High and Ultra. Ultra is meant for powerful cards. It adds 4K textures, live torch shadows and puddle reflections.
- **Running slowly?** Check that hardware acceleration is on in your browser, then choose a lower quality. **Hold 60 fps** lowers the resolution for you when needed.

## About

You are the lamplighter of Hollowmarch. One night the castle bell rings once, every light goes out, and the castle sinks into the ground. The guards who went down never came back, so you take your torch and follow them.

The game is built on [Three.js](https://threejs.org) (WebGL 2). The dungeon layout, architecture and sound are generated in code. Stone, timber, weapons, shields, leather, cloth and rusted metal are scanned assets; see [CREDITS.md](CREDITS.md).

## Controls

| Input | Action |
|---|---|
| W A S D | Move |
| Shift / Space | Run / dodge |
| Left mouse | Swing; hold for a heavy blow |
| Right mouse | Block; time it late to parry |
| F / Q / E | Firebolt / potion / interact |
| V | Look over your sword |
| P or Esc | Pause |

Gamepads work too.

## Run it on your own PC

You need [Node.js](https://nodejs.org) 18 or later, and an internet connection because Three.js and the Rapier physics engine load from a CDN. In this folder:

```
npm start
```

Then open http://localhost:5173. There is no build step.

## Updating the live game

GitHub Pages serves the `main` branch, so every push to `main` updates the live game, usually within a few minutes. `index.html` in the top folder only forwards visitors to `game/`.

## Code

| File | What it does |
|---|---|
| `game/index.html` | Page, menus and HUD |
| `game/main.js` | Game loop, player, combat, enemy AI, loot, quality presets |
| `game/world.js` | Dungeon generator, architecture, props and baked lighting |
| `game/idle.js` | What enemies do when unaware of you: idle clips, wandering, talking, taunts |
| `game/hands.js` | First-person hand animations: drinking, opening, praying, fidgets |
| `game/camp.js` | The camp fire on the title screen |
| `game/actors.js` | Enemy models, stats and animation, the torch |
| `game/interface.css` | The look of the menus, HUD, boon cards, loading screen and equipment panel |
| `game/body.js` | The player's body: walking legs, torso, torn and bloodied clothes, belt potions, slots for armour |
| `game/arms.js` | The player's arms: grip, elbow solving, cuts, lost fingers and a lost hand |
| `game/spaces.js` | Height map, hand-made rooms, stairs, pits, water, traps and secret rooms. New rooms are drawn as letters in `PIECES` |
| `game/loading.js` | Screen between floors: tips, pictures, and preloading everything on the floor |
| `game/shots/` | Its in-game screenshots |
| `game/chest.js` | Treasure chest: lock, lid, coins |
| `game/weapons.js` | Five sword shapes in five makes |
| `game/combat.js` | Marks on stone, chips, blade trails, warning flashes, fire rings |
| `game/vault.js` | Vaulted ceilings, ribs and skylights |
| `game/props.js` | Cells, cages, tombs, braziers and other furniture |
| `game/textures.js` | Packs the scanned stone (4K walls and floors on Ultra) and generates the rest |
| `game/materials.js` | Surface shader: parallax, puddles, torch shadows |
| `game/assets.js` | Loads the scanned gear and materials in `game/assets/` |
| `game/assets/foe/` | Sculpted skeleton, cloth and armour, plus a light version for shadows and distance |
| `game/assets/body/` | The player's body and clothes (built by `tools/blender/body/`) |
| `game/assets/arms/` | Rigged arm, 4K skin and the wound map |
| `tools/blender/` | Blender scripts that built them |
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
