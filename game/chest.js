// The treasure chest: a scanned, hollow chest with a working lock and lid, and a heap of coins inside.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { surf } from './materials.js';
import { GEAR } from './assets.js';
import { boxUV, at } from './world.js';
const V3 = THREE.Vector3, K = 1.1, HINGE = new V3(0, .4205, -.2571), LOCK = new V3(0, .0018, .5149); let mat, heap, gold;
export const coinMat = () => gold ||= surf('steel', { metal: 1, clean: 1, color: 0xffbe48, glow: 0xff9024, glowI: .6, soft: 1 });
let stack; // a little spill of coins, for gold lying on the floor
export function coinPile() { if (stack) return stack; let s = 5; const r = () => (s = s * 16807 % 2147483647) / 2147483647, o = []; for (let i = 0; i < 13; i++) { const a = i * 2.4, q = .008 + .058 * Math.sqrt(i / 13), y = i < 4 ? .012 : .004, R = .021 + r() * .004; o.push(boxUV(at(new THREE.CylinderGeometry(R, R, .004, 20), Math.cos(a) * q, y + r() * .003, Math.sin(a) * q, (r() - .5) * .35, 0, (r() - .5) * .35), 6)); } return stack = mergeGeometries(o); }
function coins() { let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647, o = [], h = (x, z) => .055 + .085 * Math.exp(-((x / .26) ** 2) - ((z / .15) ** 2)) + .012 * Math.sin(x * 19) * Math.cos(z * 23);
  const bed = new THREE.PlaneGeometry(.80, .44, 40, 24).rotateX(-Math.PI / 2), p = bed.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, h(p.getX(i), p.getZ(i)) - .006); bed.computeVertexNormals(); o.push(boxUV(bed, 6));
  for (let i = 0; i < 330; i++) { const x = (r() - .5) * .76, z = (r() - .5) * .40, e = .004, nx = -(h(x + e, z) - h(x - e, z)) / (2 * e), nz = -(h(x, z + e) - h(x, z - e)) / (2 * e), R = .017 + r() * .005, g = new THREE.CylinderGeometry(R, R, .0034, 16); o.push(boxUV(at(g, x, h(x, z) + .002 + r() * .008, z, nz + (r() - .5) * .9, 0, -nx + (r() - .5) * .9), 6)); }
  return mergeGeometries(o); }
export function makeChest() { mat ||= surf('g_chest'); heap ||= coins(); const g = new THREE.Group(), box = new THREE.Group(), lid = new THREE.Group(), lock = new THREE.Group(), add = (q, m, p) => { const o = new THREE.Mesh(q, m); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
  box.scale.setScalar(K); g.add(box); add(GEAR.chest.body, mat, box); add(GEAR.chest.lid, mat, lid); add(GEAR.chest.lock, mat, lock); lid.position.copy(HINGE); lock.position.copy(LOCK); lid.add(lock); box.add(lid); const pile = add(heap, coinMat(), box); pile.position.y = .035; pile.visible = false;
  return { g, lid, lock, pile }; }
// the hasp flips up, then the lid swings back and settles
export function moveChest(c, dt) { c.t += dt; const t = c.t, u = Math.min(1, t / .22); c.pile.visible = true; c.lock.rotation.x = -1.25 * u * u * (3 - 2 * u); const v = Math.max(0, t - .2) / .95, a = v < 1 ? 1 - (1 - v) ** 3 : 1; c.lid.rotation.x = -1.82 * a - (v > .55 ? .10 * Math.exp(-(v - .55) * 3.2) * Math.sin((v - .55) * 11) : 0); }
