// A small camp fire: a ring of stones, crossed logs and a bed of embers. The flame itself is drawn with the other flames
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { surf, glow } from './materials.js';
import { boxUV } from './world.js';
const rnd = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export function camp(x, y, z) { const g = new THREE.Group(), add = (l, m, cast = true) => { const o = new THREE.Mesh(boxUV(mergeGeometries(l.map(q => q.index ? q.toNonIndexed() : q)), 1.6), m); o.castShadow = cast; o.receiveShadow = true; g.add(o); return o; }, stones = [], logs = [], coal = [];
  for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283 + rnd(i, 1) * .2, s = .085 + rnd(i, 2) * .04, q = new THREE.IcosahedronGeometry(s, 2), p = q.attributes.position; for (let j = 0; j < p.count; j++) { const X = p.getX(j), Y = p.getY(j), Z = p.getZ(j), n = 1 + .16 * Math.sin(X * 40 + i) * Math.sin(Z * 37 + i * 2) + .1 * Math.sin(Y * 50 + i * 3); p.setXYZ(j, X * n * 1.15, Y * n * .75, Z * n); } q.computeVertexNormals(); q.rotateY(rnd(i, 3) * 6).translate(Math.cos(a) * .42, s * .5, Math.sin(a) * .42); stones.push(q); }
  for (let i = 0; i < 6; i++) { const L = .5 + rnd(i, 4) * .16, q = new THREE.CylinderGeometry(.034 + rnd(i, 5) * .012, .045, L, 12, 5), p = q.attributes.position; for (let j = 0; j < p.count; j++) { const w = Math.sin(p.getY(j) * 14 + i) * .008; p.setX(j, p.getX(j) + w); } q.computeVertexNormals(); q.rotateZ(1.05 + rnd(i, 6) * .22).translate(.17, .13, 0).rotateY(i / 6 * 6.283 + rnd(i, 7) * .4); logs.push(q); }
  for (let i = 0; i < 34; i++) { const a = rnd(i, 8) * 6.283, r = Math.sqrt(rnd(i, 9)) * .27; coal.push(new THREE.IcosahedronGeometry(.02 + rnd(i, 10) * .02, 0).translate(Math.cos(a) * r, .015 + (1 - r / .27) * .035, Math.sin(a) * r)); }
  add(stones, surf('carved', {})); add(logs, surf('branch', { color: 0x6a4a38 }), false); const e = add(coal, camp.m ||= glow(5, 1.1, .16), false); e.receiveShadow = false; g.position.set(x, y, z); return g; }
