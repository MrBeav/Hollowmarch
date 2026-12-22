// Loads scanned materials and gear (Poly Haven, CC0). Everything else in the game is still generated in code.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { EXT } from './materials.js';
export const GEAR = {}; // name -> [{ m: material key, g: geometry }]
export const BODY = {}; // the player's body: header and buffers
export const ARM = {}; // the player's arm: header, buffers and wound maps
export const FOE = {}, LOW = {}; // LOW: light version for shadows and distance
// // sculpted skeleton: one entry per bone, plus simulated cloth
const MATS = ['corroded', 'rust', 'leather', 'linen', 'hessian', 'branch', 'banner'], MODELS = ['estoc', 'mace', 'warhammer', 'shield'];
let above; export const loadTown = aniso => above ||= Promise.all(['shingle', 'plaster'].map(async k => { const T = new THREE.TextureLoader(), at = s => T.loadAsync(new URL(`./assets/mat/${k}_${s}.webp`, import.meta.url).href), [c, n, r] = await Promise.all([at('c'), at('n'), at('r')]); for (const t of [c, n, r]) { t.anisotropy = aniso; t.wrapS = t.wrapT = THREE.RepeatWrapping; } c.colorSpace = THREE.SRGBColorSpace; EXT[k] = { c, n, r, flip: 1 }; }));
export async function loadAssets(aniso, onStep) {
  const T = new THREE.TextureLoader(), G = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), at = p => new URL('./assets/' + p, import.meta.url).href; let done = 0, total = 0;
  const track = p => { total++; return p.then(r => { onStep(++done / total); return r; }); };
  const set = async (path, tile) => { const [c, n, r] = await Promise.all(['c', 'n', 'r'].map(s => track(T.loadAsync(at(`${path}_${s}.webp`)))));
    for (const t of [c, n, r]) { t.anisotropy = aniso; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = tile; } c.colorSpace = THREE.SRGBColorSpace; return { c, n, r, flip: tile ? 1 : -1 }; };
  const bones = async () => { [EXT.x_bone, EXT.x_spider] = await Promise.all([set('foe/bone', false), set('foe/spider', false)]); }, foe = async (file, to = FOE) => { const f = await track(G.loadAsync(at(`foe/${file}.glb`))); f.scene.updateMatrixWorld(true); f.scene.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone().applyMatrix4(o.matrixWorld), w = g.attributes.uv1; for (const a in g.attributes) if (!['position', 'normal', 'uv'].includes(a)) g.deleteAttribute(a); to[o.userData.part] = { g, w }; }); };
  const arms = async () => { const [b, x, w, i] = await Promise.all([track(fetch(at('arms/arms.bin')).then(r => { if (!r.ok) throw new Error('fetch arms ' + r.status); return r.arrayBuffer(); })), set('arms/skin', false), track(T.loadAsync(at('arms/wound.webp'))), track(T.loadAsync(at('arms/woundid.png')))]);
    const n = new DataView(b).getUint32(0, true); ARM.h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); ARM.b = b; ARM.o = 4 + n; EXT.skin = x; for (const t of [w, i]) { t.flipY = false; t.colorSpace = THREE.NoColorSpace; } w.anisotropy = aniso; i.magFilter = i.minFilter = THREE.NearestFilter; i.generateMipmaps = false; ARM.wound = w; ARM.id = i; };
  const chest = async () => { const [f, x] = await Promise.all([track(G.loadAsync(at('gear/chest.glb'))), set('gear/treasure_chest', false)]); EXT.g_chest = x; GEAR.chest = {}; f.scene.updateMatrixWorld(true); f.scene.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone().applyMatrix4(o.matrixWorld); for (const a in g.attributes) if (!['position', 'normal', 'uv'].includes(a)) g.deleteAttribute(a); GEAR.chest[o.userData.part] = g; }); };
  const body = async () => { const b = await track(fetch(at('body/body.bin')).then(r => { if (!r.ok) throw new Error('fetch body ' + r.status); return r.arrayBuffer(); })), n = new DataView(b).getUint32(0, true); BODY.h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); BODY.b = b; BODY.o = 4 + n; };
  await Promise.all([chest(), arms(), body(), bones(), foe('skeleton'), foe('armour'), foe('robe'), foe('spider'), foe('low', LOW), ...MATS.map(async k => { EXT[k] = await set('mat/' + k, true); }), ...MODELS.map(async k => {
    const f = await track(G.loadAsync(at(`gear/${k}.glb`))), parts = []; f.scene.updateMatrixWorld(true); f.scene.traverse(o => { if (o.isMesh) parts.push({ m: 'g_' + o.userData.mat, g: o.geometry.clone().applyMatrix4(o.matrixWorld) }); });
    for (const p of parts) { for (const a in p.g.attributes) if (!['position', 'normal', 'uv'].includes(a)) p.g.deleteAttribute(a); p.g = p.g.index ? p.g.toNonIndexed() : p.g; p.g.userData.raw = true; }
    GEAR[k] = parts; await Promise.all([...new Set(parts.map(p => p.m))].map(async m => { EXT[m] ||= await set('gear/' + m.slice(2), false); })); })]);
}
