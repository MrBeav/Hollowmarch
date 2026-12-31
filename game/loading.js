// Compile the floor and shared equipment without forcing hidden rooms through the renderer.
import * as THREE from 'three';
import { EXT } from './materials.js';
import { ARM } from './assets.js';
import { THEMES } from './world.js';
import { MAKES, SHAPES, sword } from './weapons.js';
import { MIN_VARIANTS, makeEnemy } from './actors.js';
const $ = id => document.getElementById(id), nap = (ms = 0) => new Promise(r => setTimeout(r, ms));
const SHOTS = [['crypts-1', 'crypts-2', 'crypts-3', 'crypts-4'], ['bones-1', 'bones-2', 'bones-3', 'bones-4'], ['cinder-1', 'cinder-2', 'cinder-3']];
const TIPS = [
  'A pale flash on a weapon means you can block it. A red flash means get out of the way.',
  'Raise your guard just before a blow lands and you will parry it, leaving the enemy open.',
  'Staggered enemies take 40% more damage. Parry, then strike.',
  'Hold the left mouse button for a heavy blow. It hits twice as hard and costs more than twice the stamina.',
  'Aim for the skull. Blows to the head do a third more damage.',
  'Cut at the legs of the walking dead and they slow down.',
  'The third swing in a row is the strongest one.',
  'Nothing can hurt you in the middle of a dodge, not even the Warden\'s ring of fire.',
  'Archers and Ash Cantors keep their distance. Use pillars to break their line of sight.',
  'Crypt Breakers are slow. Let the hammer come down, then step in.',
  'Smash barrels and urns. Some hide gold or a potion.',
  'The Keybearer shows as an amber dot on your map, once it has noticed you.',
  'Treasure chests show as gold dots on your map. The great door shows as blue.',
  'Each altar answers one prayer. It heals you, and gives back fingers or a hand you have lost.',
  'Potions close your cuts as well as restoring health.',
  'If you lose your torch hand, stay alive for six seconds and you will lash the torch to the stump.',
  'A shield can turn a quick cut. A heavy blow goes straight through it.',
  'If you empty your stamina by running, you must catch your breath before you can run again.',
  'A crack in a wall means something was walled up behind it. Hit it with your sword until it falls.',
  'Heavy blows send enemies flying. Fight them beside a pit and let the drop do the work.',
  'A stone plate that clicks underfoot has spikes below it. Keep moving, or lure something else onto it.',
  'Swinging blades keep perfect time. Watch one full swing, then go.',
  'Traps hurt the dead as much as they hurt you.',
  'Barrels and crates have weight. Knock one into an enemy, or shove it down a pit.',
  'A fireball throws everything near it. Stand clear of loose crates.',
  'Wading slows you down. Fight on dry stone if you can.',
  'If you fall, you will haul yourself back up, but it will cost you.',
  'Orrun charges in a straight line. Put a wall behind you, then get out of the way.'];
const pics = {}; export function preloadShots() { SHOTS.flat().reduce((p, n) => p.then(() => { const i = pics[n] = new Image(); i.src = new URL(`./shots/${n}.webp`, import.meta.url).href; return i.decode().catch(() => {}); }), Promise.resolve()); }
let lastTip = -1, lastShot = -1, timer; const calm = matchMedia('(prefers-reduced-motion:reduce)');
function tip(depth) { let i; do i = Math.random() * TIPS.length | 0; while (i === lastTip || (i === TIPS.length - 1 && depth % 3)); lastTip = i; $('tt').textContent = TIPS[i]; }
export const trip = {
  async open(depth) { const th = (depth - 1) % 3, l = SHOTS[th]; let i; do i = Math.random() * l.length | 0; while (l.length > 1 && i === lastShot); lastShot = i; const src = new URL(`./shots/${l[i]}.webp`, import.meta.url).href, im = $('tp'); $('th').textContent = THEMES[th].name; $('tf').textContent = `Floor ${depth}`; $('tn2').textContent = ''; $('ts').textContent = ''; this.bar(0); tip(depth); $('trip').classList.remove('out'); $('trip').hidden = false; this.t = performance.now();
    if (im.src !== src) { im.src = src; } im.classList.remove('in'); await Promise.race([im.decode().catch(() => {}), nap(900)]); im.classList.add('in'); clearInterval(timer); timer = setInterval(() => tip(depth), 6500); await nap(60); },
  bar(f, text) { $('tb').style.transform = `scaleX(${f})`; $('tripProgress').setAttribute('aria-valuenow', Math.round(Math.max(0, Math.min(1, f)) * 100)); if (text) $('ts').textContent = text; },
  // stay long enough to read the tip, then fade
  async close(min) { this.bar(1, 'Ready'); await nap(Math.max(0, min - (performance.now() - this.t))); clearInterval(timer); if (!calm.matches) { $('trip').classList.add('out'); await nap(320); } $('trip').hidden = true; },
  // the browser only hands over the mouse after a click, so ask for one if it was let go
  async click() { $('ts').textContent = ''; $('tn2').textContent = 'Click to continue'; await new Promise(r => { const f = () => { removeEventListener('pointerdown', f); removeEventListener('keydown', f); r(); }; addEventListener('pointerdown', f); addEventListener('keydown', f); }); } };

let shared = false, kept = null; // textures, swords and loot stay loaded for the whole session
export async function warm({ renderer: R, post, scene, cam, foes, W, arms, extras }, step) {
  const add = new THREE.Group(); add.userData.crowd = true; const extra = [], T0 = performance.now(); let brk = performance.now(); const breathe = async () => { if (performance.now() - brk > 24) { await nap(); brk = performance.now(); } };
  if (!shared) { const tex = new Set([ARM.wound, ARM.id]); for (const k in EXT) for (const s of ['c', 'n', 'r']) if (EXT[k]?.[s]) tex.add(EXT[k][s]); let i = 0; for (const t of tex) { R.initTexture(t); step(.35 * ++i / tex.size, 'Unpacking the armoury'); await breathe(); }
    kept = new THREE.Group(); const names = ['Pitted Arming Sword']; for (const m of MAKES) for (const s of SHAPES) names.push(`${m} ${s}`); i = 0; for (const n of names) { kept.add(sword(n), sword(n, true)); step(.35 + .2 * ++i / names.length, 'Sharpening swords'); await breathe(); } kept.add(...extras()); shared = true; }
  // the Warden calls up skeletons that are not on the floor yet
  if (W.boss) for (let i = 0; i < MIN_VARIANTS; i++) { const e = makeEnemy('skeleton', i, 1); extra.push(e); add.add(e.mesh); await breathe(); }
  const previous=R.getRenderTarget();
  try {
    step(.6,'Waking the dead');await nap();
    for(const e of [...foes,...extra]){
      const skeleton=e.mesh.skeleton;
      if(!skeleton.boneTexture)skeleton.computeBoneTexture();
      R.initTexture(skeleton.boneTexture);
      // The actor owns its shadow mesh. Crowns and other attachments can be groups.
      e.mesh.userData.lod?.(cam.position.distanceTo(e.mesh.position));
    }
    add.add(kept);add.position.copy(cam.position);scene.add(add);
    scene.updateMatrixWorld(true);
    R.setRenderTarget(post.main);
    step(.78,'Lighting the torches');await nap();
    await R.compileAsync(scene,cam);
  } finally {
    R.setRenderTarget(previous);
    scene.remove(add);add.remove(kept);
    for(const e of extra)e.mesh.skeleton.dispose();
  }
  // Warm only the visible frame. Avoid three synchronous GPU readbacks.
  step(.96,'Opening the gates');await nap();
  arms.R.show();arms.L.show();
  post.render(scene,cam);
  warm.ms=performance.now()-T0;
}
