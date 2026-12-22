// The story: the opening in the town, the scene after the Warden falls, and a line or two on each floor.
import * as THREE from 'three';
import { town, X0, HERO } from './town.js';
const $ = i => document.getElementById(i), V3 = THREE.Vector3, ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, lerp = (a, b, t) => a + (b - a) * t;
export const FLOORS = {
  1: 'The castle’s own crypts, under the river now. Hang on to your light.',
  2: 'The priests still sing down here. It isn’t for us any more.',
  3: 'Captain Orrun held this door so others could run. He is still holding it.' };
const DEEP = ['The castle has sunk again. The same halls, further from the sky.', 'You can feel it breathing through the floor.', 'Orrun is on his feet again. It won’t let him rest.'];
export const floorLine = d => FLOORS[d] || DEEP[(d - 1) % 3];
let timer; export function tell(t, secs = 4) { const e = $('tale'); e.style.opacity = e.style.transition = ''; clearTimeout(timer); e.textContent = t; e.classList.add('on'); if (secs) timer = setTimeout(hush, secs * 1000); }
export function hush() { clearTimeout(timer); const e = $('tale'); e.style.opacity = e.style.transition = ''; e.classList.remove('on'); }

// path: [time, x, z, yaw, pitch]. The camera eases from one to the next
const WALK = [[0, X0 + .3, 89.6, .05, .02], [4.9, X0 - 1.75, 80.7, .62, .10], [6.3, X0 - 2.0, 80.35, .98, .26], [8.4, X0 - 1.95, 80.3, .90, .24], [11.2, X0 - .5, 78.6, .0, .20], [15.6, X0 - .2, 77.8, .0, .235], [24.6, X0 - .1, 77.4, .0, .10]];
const DOWN = [[0, X0 - .5, 50.5, -.02, .05], [5.8, X0 - .15, 43.9, -.03, .0], [7.2, X0 + .1, 43.1, -.42, -.27], [9.4, X0 + .1, 43.0, -.40, -.30], [11.2, X0 + .02, 41.6, .0, -.30], [16.6, X0, 33.6, .0, -.36]];
const HOME = [[0, X0 + .1, 82.9, .30, .03], [3.6, X0 - 1.95, 80.4, .95, .22], [6.4, X0 - 2.0, 80.3, .97, .25], [9.2, X0 - .7, 79.8, -.42, .05], [12.6, X0 - .3, 79.6, .02, .04], [17.6, X0 - .2, 79.2, .0, .02]];
const along = (path, t) => { let i = 0; while (i < path.length - 2 && t > path[i + 1][0]) i++; const p = k => path[Math.min(path.length - 1, Math.max(0, k))], a = p(i), b = p(i + 1), u = Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))), m = (k, j) => (p(k + 1)[j] - p(k - 1)[j]) / ((p(k + 1)[0] - p(k - 1)[0]) || 1) * (k <= 0 || k >= path.length - 1 ? 0 : 1), h = b[0] - a[0], u2 = u * u, u3 = u2 * u; return [1, 2, 3, 4].map(j => (2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * h * m(i, j) + (-2 * u3 + 3 * u2) * b[j] + (u3 - u2) * h * m(i + 1, j)); };

// g gives the scene what it needs from the game: { P, anim, view, fade, snd, sparks, flames, armed, shake }
export class Scene3 {
  constructor(W, g, kind) { this.W = W; this.g = g; this.kind = kind; this.t = 0; this.cues = new Set(); this.over = false; this.part = kind === 'end' ? 2 : 0; this.path = kind === 'end' ? HOME : WALK; this.burn(kind === 'end' ? 'dark' : 'dusk'); W.after(kind === 'end'); if (kind === 'end') { W.blade.visible = false; } W.windows(W.wins); W.smoke(0); W.keep.position.y = 0; W.keep.rotation.set(0, 0, 0); g.armed(false); g.P.pitch = 0; this.dip = 1; }
  burn(k) { this.g.flames(this.W.light(k)); }
  say(t, text, secs) { const u = this.t - t; if (u > 0 && u < secs + 1.4) { const o = Math.min(ss(0, .8, u), 1 - ss(secs, secs + .8, u)); this.words = [text, o]; } }
  at(t, f) { if (this.t >= t && !this.cues.has(t + this.part * 100)) { this.cues.add(t + this.part * 100); f(); } }
  step(dt) { this.t += dt; const { g, W } = this, t = this.t, P = g.P, a = g.anim(), px = P.x, pz = P.z; let fade = 1, fov = 0; this.words = null;
    const [x, z, yaw, pitch] = along(this.path, t); P.x = x; P.z = z; P.yaw = yaw; P.pitch = pitch; P.gy = 0;
    if (this.part === 0) { fov = -30 * ss(9.4, 13.4, t); fade = ss(.1, 1.7, t) * (1 - ss(24.0, 24.6, t));
      this.say(1.7, 'Every night, I lit the lamps.', 3.6); this.at(5.95, () => { a.cast = .4; g.snd('swing', 0, .35); }); this.at(6.2, () => { this.burn('lit'); g.snd('fire', -.2, .5); this.puff(); });
      this.say(8.3, 'Up at the castle, they never needed me.', 3); this.at(12.0, () => g.snd('bell', .05, 1)); this.say(12.5, 'Then the bell rang, once.', 2.8);
      W.windows(Math.round(W.wins * (1 - ss(13.1, 15.0, t)))); this.at(15.35, () => { this.burn('dark'); g.snd('swing', 0, .4); }); this.at(15.44, () => this.burn('lit')); this.at(15.62, () => { this.burn('dark'); g.snd('snuff', 0, 1); });
      this.at(16.5, () => g.snd('rumble', 0, 1)); this.at(17.2, () => g.snd('boom', 0, .9)); this.say(18.9, 'And the castle went into the ground.', 4); this.at(20.6, () => g.snd('boom', .2, .7));
      const s = Math.max(0, t - 16.6), sink = s < 1 ? s * s * .5 : .5 + (s - 1) * 1.6 + (s - 1) ** 2 * .75; W.keep.position.y = -Math.min(52, sink * 1.25); W.keep.rotation.z = Math.min(.055, s * .009); W.keep.rotation.x = Math.min(.04, s * .006); W.smoke(ss(.3, 5, s) * (1 - .35 * ss(6.5, 9, s))); if (s > 0) { g.shake(ss(0, .6, s) * (1 - ss(6.2, 7.6, s)) * .62 + .05); }
      if (t > 24.65) { this.part = 1; this.t = 0; this.path = DOWN; W.after(true); W.smoke(0); this.burn('gate'); g.mist(.022); g.cut(); } }
    else if (this.part === 1) { fov = -8; fade = ss(0, 1.1, t) * (1 - ss(14.6, 16.4, t)); this.say(1.0, 'They sent the guards down. None came back.', 4); this.say(6.0, 'Something down there is afraid of fire.', 3.2);
      this.at(8.3, () => { a.eq = .5; g.snd('key', .2, .6); }); if (t > 8.55 && W.blade.visible) { W.blade.visible = false; g.armed(true); } this.say(10.6, 'So I took my torch.', 3.6); if (z < 38.95) P.gy = -Math.min(6.9, (38.95 - z) / .375 * .29);
      this.at(14.6, () => g.snd('gate', 0, .5)); if (t > 16.5) this.over = true; }
    else { fade = ss(.2, 1.8, t) * (1 - ss(16.4, 17.5, t)); this.say(1.0, 'Orrun fell before sunrise.', 3); this.at(4.55, () => { a.cast = .4; }); this.at(4.8, () => { this.burn('one'); g.snd('fire', -.2, .5); this.puff(); }); this.say(6.7, 'One by one, the lamps came back.', 3.2); this.at(7.6, () => { this.burn('lit'); g.snd('fire', .2, .35); });
      this.at(12.2, () => g.snd('rumble', 0, .5)); this.say(12.6, 'But something under the castle is still breathing.', 4); if (t > 12.3 && t < 15) g.shake(.10); for (const [k, m] of [[13.2, 'dark'], [13.34, 'lit'], [13.6, 'dark'], [13.68, 'lit']]) this.at(k, () => this.burn(m)); if (t > 17.6) this.over = true; }
    const v = Math.hypot(P.x - px, P.z - pz) / Math.max(dt, .001); a.v = lerp(a.v || 0, v < 9 ? Math.min(4, v * 1.5) : 0, 1 - Math.exp(-dt * 6)); a.bob += Math.min(v, 9) * dt * 1.9; this.foot = (this.foot || 0) + Math.min(v, 9) * dt; if (this.foot > 1.45) { this.foot = 0; g.snd('step', 0, .55); } P.y = 1.66 + P.gy; g.fade(fade); this.fov = fov; const e = $('tale'); if (this.words) { if (e.textContent !== this.words[0]) e.textContent = this.words[0]; } e.style.transition = 'none'; e.style.opacity = this.words ? this.words[1] : 0; }
  puff() { for (let i = 0; i < 16; i++) this.g.sparks.add(HERO[0], HERO[1], HERO[2], (Math.random() - .5) * 1.1, .4 + Math.random() * 1.3, (Math.random() - .5) * 1.1, 9, 3.6, .7, .006, .7, 2); }
}
export { town };
