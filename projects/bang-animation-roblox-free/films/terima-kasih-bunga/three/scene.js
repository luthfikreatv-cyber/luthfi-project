// scene.js — "Di Kota Ini, Terima Kasih Menumbuhkan Bunga"
// Film pertama bang-animation-roblox-free. 9:16, 30 fps, frame 1 = 0.00 s, 1804 frame (±60,1 dtk).
// Shot terkunci ke audio/words.json (estimasi proporsional; lihat README film).
import { createEngine, PI, THREE, num } from './lib/engine.js';
import { createKit } from './lib/kit.js';
import { createAvatarKit, EXPR } from './lib/avatar.js';
import { actor, cameraCuts, headingTo } from './lib/anim.js';
import { createCrowd, clearPath } from './lib/crowd.js';
import { createBuildings } from './lib/buildings.js';
import { createSky } from './lib/sky.js';
import { createCinematic } from './lib/cinematic.js';
import * as CT from './lib/codetex.js';

// ?w=360&h=640 untuk render preview resolusi rendah di CPU; default final 1080x1920
const E = createEngine({ width: num('w', 1080), height: num('h', 1920), fps: 30, lens: 36, sky: '#9FD3FF' });
const sky = createSky(E, { time: 'day', seed: 7 });
const { mat, box, panel } = createKit(E);
const AV = createAvatarKit(E);
const B = createBuildings(E);

// ---------------------------------------------------------------- set: jalan perumahan
box('ground', [34, 34, 0.2], [0, 8, -0.1], mat('grass', { map: CT.grass({ base: '#7FBF5A' }), tile: 0.42, rough: 0.98 }), 0);
box('street', [34, 3.4, 0.02], [0, 0.6, 0.01], mat('asphalt', { map: CT.asphalt({ base: '#5E6068' }), tile: 0.55, rough: 0.97 }), 0);
box('sidewalk', [34, 1.1, 0.04], [0, 2.85, 0.02], mat('paving', { map: CT.paving({ base: '#D8CDBA', grout: '#A99B83', n: 4 }), tile: 0.75, rough: 0.92 }), 0);
for (let x = -14; x <= 14; x += 2.4) box('dash' + x, [1.1, 0.14, 0.015], [x, 0.6, 0.03], mat('dash', { color: '#F7E7A0', rough: 0.8 }), 0);

const HOUSES = [
  { x: -7.2, walls: 'siding', wall: '#B8D8B0', roof: 'gable', ridge: 'y', roofColor: '#7A4A2A', door: '#2F6FB0' },
  { x: -3.6, walls: 'brick', wall: '#B5654A', roof: 'gable', ridge: 'x', roofColor: '#5B6B7A', door: '#7A2E2E', floors: 2, chimney: true },
  { x: 0, walls: 'siding', wall: '#F4E1C1', roof: 'gable', ridge: 'y', pitch: 1.0, roofColor: '#B6452C', door: '#2E7D5B', porch: true },
  { x: 3.6, walls: 'plain', wall: '#F2C14E', roof: 'hip', roofColor: '#3E464F', door: '#5B3A8E' },
  { x: 7.2, walls: 'stucco', wall: '#C9B8A6', roof: 'gable', ridge: 'x', roofColor: '#6B4A35', door: '#4A3626', pakTua: true },
];
for (const h of HOUSES) {
  B.house({ at: [h.x, 8.6, 0], floors: h.floors || 1, walls: h.walls, wall: h.wall, roof: h.roof,
            ridge: h.ridge, pitch: h.pitch, roofColor: h.roofColor, chimney: !!h.chimney,
            door: { x: 0.55, color: h.door }, windows: { x: [-0.85, 0.85] },
            porch: h.porch ? { depth: 1.0, w: 1.8 } : undefined });
  box('yard' + h.x, [3.1, 2.6, 0.05], [h.x, 5.6, 0.025],
      h.pakTua ? mat('dry', { map: CT.drySoil({ base: '#B08A5A' }), tile: 0.85, rough: 1 }) : mat('yardgrass', { map: CT.grass({ base: '#69B04C', seed: 58 }), tile: 0.8, rough: 0.98 }), 0.01);
  B.fence({ from: [h.x - 1.55, 4.25], to: [h.x + 1.55, 4.25], h: 0.55, color: h.pakTua ? '#9A7B5A' : '#F4F1EA' });
}
B.dress({ area: [-13, 11, 13, 14], items: { tree: 7, pine: 3 }, seed: 8, minGap: 1.8 });
B.dress({ area: [-11, 3.2, 11, 3.9], items: { bush: 5, pot: 3, mailbox: 2 }, seed: 4, minGap: 1.1,
          avoid: [[0, 3.5, 1.2], [7.2, 3.5, 1.4]] });
for (const x of [-5.4, 1.8, 9.6]) B.lamp({ at: [x, 2.6, 0], h: 3.1 });
box('board', [1.8, 0.12, 2.2], [-1.9, 3.9, 1.75], mat('boardwood', { map: CT.woodPlanks(), tile: 1.2 }), 0.03);
box('boardleg', [0.12, 0.12, 0.8], [-1.9, 3.95, 0.4], mat('boardwood2', { color: '#7A5230' }), 0.01);
panel('rule', CT.sign({ number: '', text: 'TERIMA\nKASIH =\nBUNGA', icon: 'none', ban: false, bg: '#FFF6DF', ink: '#2E5B2E' }),
      [1.5, 1.85], [-1.9, 3.82, 1.8]);

// ---------------------------------------------------------------- bunga (pop per frame lahir)
const PETALS = ['#FF6B9D', '#FFD93D', '#FF8C42', '#C77DFF', '#FF5D5D', '#FFFFFF', '#6BCBFF'];
const stemM = mat('stem', { map: CT.leaf({ color: '#3E8E3E', seed: 68 }), tile: 3, rough: 0.85 });
const leafM = mat('leaf', { map: CT.leaf({ color: '#57A64B' }), rough: 0.85 });
const centerM = mat('center', { map: CT.flowerCenter({ color: '#FFB703' }), rough: 0.75 });
const petalM = PETALS.map((c, i) => mat('petal' + i, { map: CT.petal({ color: c, seed: 70 + i }), rough: 0.6 }));
const flowers = [];
const rng = CT.rng(42);
function flower(x, y, birth, big = 1) {
  const g = new THREE.Group();
  g.position.set(x, y, 0.05);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.02, 0.34, 6).rotateX(PI / 2), stemM);
  stem.position.z = 0.17; stem.castShadow = true; g.add(stem);
  const leaf = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), leafM);
  leaf.scale.set(1.4, 0.6, 0.35); leaf.position.set(0.07, 0, 0.13); g.add(leaf);
  const head = new THREE.Group(); head.position.z = 0.37; g.add(head);
  const pm = petalM[Math.floor(rng() * petalM.length)];
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * PI * 2;
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.075, 10, 8), pm);
    p.scale.set(1, 0.55, 0.45);
    p.position.set(Math.cos(a) * 0.095, Math.sin(a) * 0.095, 0);
    p.rotation.z = a; p.castShadow = true; head.add(p);
  }
  const c = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), centerM);
  c.scale.z = 0.6; c.position.z = 0.03; head.add(c);
  g.scale.setScalar(0.0001);
  E.SET.add(g);
  flowers.push({ g, birth, big });
}
for (const h of HOUSES.filter((h) => !h.pakTua)) {
  for (let i = 0; i < 26; i++) flower(h.x - 1.35 + rng() * 2.7, 4.55 + rng() * 2.1, i < 10 ? 1 : 80 + Math.floor(rng() * 150));
  for (let i = 0; i < 12; i++) flower(h.x - 1.3 + rng() * 2.6, 4.5 + rng() * 0.5, 760 + Math.floor(rng() * 330), 1.15);
}
for (let i = 0; i < 85; i++) flower(7.2 - 1.45 + rng() * 2.9, 4.45 + rng() * 2.3, 1477 + Math.floor(rng() * 190), 1.25);
for (let i = 0; i < 30; i++) flower(5.2 + rng() * 4.4, 3.1 + rng() * 1.0, 1500 + Math.floor(rng() * 170), 1.2);

// ---------------------------------------------------------------- cast
const NARRATOR = AV.buildAvatar('Narator', {
  outfit: { front: CT.hoodieFront({ color: '#12808A', badge: 'star', badgeColor: '#FFD93D', size: 1536 }),
            back: CT.hoodieBack({ color: '#12808A', size: 1536 }), sleeve: CT.sleeve({ color: '#12808A', w: 768, h: 1536 }),
            leg: CT.jeansSneakers({ denim: '#3A4A7A', stripe: '#FFD93D', w: 768, h: 1536 }) },
  faces: CT.faceSheet({ freckles: true, blush: true, eyes: 'round', cell: 768 }),
  skin: '#C68642', hair: { color: '#1E1A17', cap: 0.45, back: 'short', fringe: 'curtain', top: 'curly', volume: 1.15 },
  scale: 0.92, seed: 5,
});
const PAKTUA = AV.buildAvatar('PakTua', {
  outfit: { front: CT.tshirt({ color: '#7A6A53', graphic: 'none', w: 1536, h: 1536 }), back: CT.tshirt({ color: '#7A6A53', graphic: 'none', w: 1536, h: 1536 }),
            sleeve: CT.sleeve({ color: '#7A6A53', w: 768, h: 1536 }), leg: CT.jeansSneakers({ denim: '#5A4A38', stripe: '#8A7A63', w: 768, h: 1536 }) },
  faces: CT.faceSheet({ glasses: 'round', mustache: 'bushy', wrinkles: true, brows: 'thick', eyes: 'narrow', cell: 768 }),
  skin: '#E0AC82', hair: { color: '#EDEDED', cap: 0.3, back: 'neck', sides: 'long', fringe: 'none', top: 'flat' },
  scale: 1.08, seed: 9,
});
{
  const hatM = mat('hat', { map: CT.straw({ color: '#D9B36A' }), rough: 0.9 });
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.03, 24).rotateX(PI / 2), hatM);
  brim.position.z = 0.30; brim.castShadow = true; PAKTUA.neck.add(brim);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(0.17, 18, 12), hatM);
  dome.scale.z = 0.75; dome.position.z = 0.33; dome.castShadow = true; PAKTUA.neck.add(dome);
}
const shovel = new THREE.Group();
{
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.95, 8).rotateX(PI / 2),
                                mat('shovelwood', { map: CT.woodPlanks({ light: '#C08A4E', dark: '#8A5A2E', rows: 5 }), tile: 2, rough: 0.8 }));
  handle.position.z = 0.55; shovel.add(handle);
  const blade = box('blade', [0.2, 0.04, 0.3], [0, 0, 0], mat('blade', { color: '#9AA5B1', rough: 0.35 }), 0.02);
  E.SET.remove(blade); blade.position.z = 0.08; shovel.add(blade);
  shovel.visible = false; E.SET.add(shovel);
}
const sack = box('sack', [0.42, 0.34, 0.55], [0, 0, -5], mat('sack', { map: CT.burlap({ color: '#B99B6B' }), tile: 1.6, rough: 0.98 }), 0.09);
sack.visible = false;

const crowd = createCrowd(E, AV, { count: 22, area: [-6.5, -0.6, 3.2, 2.0], seed: 11, minGap: 0.8,
  avoid: [...clearPath([[-2.2, 1.2], [2.2, 1.2]], 0.9), [7.2, 1.2, 1.2]] });
crowd.react(360, 'look', { at: [7.2, 5.2] });
crowd.react(392, 'point', { at: [7.2, 5.2] });
crowd.react(470, 'calm');
crowd.react(1477, 'cheer');
crowd.react(1681, 'look', { at: [3.2, -2] });
crowd.react(1763, 'jump');
crowd.react(1793, 'cheer');
const queue = createCrowd(E, AV, { count: 14, area: [1.6, 0.2, 5.9, 2.0], seed: 23, minGap: 0.62,
  faceToward: [7.2, 4.6] });
queue.react(1477, 'cheer');
queue.react(1681, 'look', { at: [3.2, -2] });
queue.react(1763, 'jump');

// ---------------------------------------------------------------- lampu
const hemi = E.lights.hemi('#9FD3FF', '#E8E2D6', 0.75);
const sun = E.lights.sun({ target: [0, 4, 1], euler: [50, 10, -35], intensity: 3.0, size: 13 });
E.lights.area([0, -8, 5], [0, 4, 1], 1.1, 14, 8, [0.95, 0.97, 1.0]);

// ---------------------------------------------------------------- animasi karakter
const N = actor(NARRATOR);
N.expr(1, EXPR.smile);
N.loc(1, [-2.2, 1.2, 0]).rot(1, [0, 0, 0.5]).pose(1, { armR: [-1.4, 0, 0.5] });
N.walk(60, 140, [-2.2, 1.2], [1.6, 1.1], { step: 5, amp: 0.6 });
N.loc(244, [1.6, 1.1, 0]).rot(244, [0, 0, headingTo(1, 0.4)]).pose(244, { armR: [-1.5, 0, 0.4] });
N.loc(245, [4.6, 1.4, 0]).rot(245, [0, 0, headingTo(2.6, 3.6)]).pose(245, { armR: [-1.5, 0, 0.4] }).expr(245, EXPR.surprised);
N.loc(349, [4.6, 1.4, 0]).pose(349, { armR: [-1.5, 0, 0.4] });
N.loc(350, [3.4, 0.9, 0]).rot(350, [0, 0, headingTo(3.8, 4.2)]).pose(350).expr(350, EXPR.sad);
N.loc(485, [3.4, 0.9, 0]).pose(485);
N.loc(486, [-0.6, 3.4, 0]).rot(486, [0, 0, 0.3]).pose(486, { neck: [0.25, 0, 0] }).expr(486, EXPR.sleep);
N.loc(561, [-0.6, 3.4, 0]).pose(561, { neck: [0.25, 0, 0] });
N.loc(562, [0.4, 2.9, 0]).rot(562, [0, 0, headingTo(1, 0.2)]).pose(562, { neck: [0, 0, -0.5] }).expr(562, EXPR.surprised);
N.loc(743, [0.4, 2.9, 0]).pose(743, { neck: [0, 0, -0.5] });
N.loc(744, [1.8, 2.7, 0]).rot(744, [0, 0, headingTo(1, 0.5)]).pose(744, { armL: [-2.4, 0, -0.5], armR: [-2.4, 0, 0.5] });
N.loc(846, [1.8, 2.7, 0]).pose(846, { armL: [-2.4, 0, -0.5], armR: [-2.4, 0, 0.5] });
N.loc(847, [-1.4, 2.5, 0]).rot(847, [0, 0, headingTo(1, 0.6)]).pose(847).expr(847, EXPR.smile);
N.walk(900, 1040, [-1.4, 2.5], [2.6, 2.4], { step: 6, amp: 0.5 });
N.loc(1056, [2.6, 2.4, 0]).pose(1056);
N.loc(1057, [2.2, 3.6, 0]).rot(1057, [0, 0, headingTo(0.4, 1)]).pose(1057, { armR: [-1.6, 0, 0.3] });
N.loc(1120, [2.2, 3.6, 0]).pose(1120, { armR: [-1.6, 0, 0.3] });
N.loc(1121, [5.2, 3.2, 0]).rot(1121, [0, 0, headingTo(2, 2.2)]).pose(1121, { neck: [0.3, 0, 0] }).expr(1121, EXPR.sad);
N.loc(1340, [5.2, 3.2, 0]).pose(1340, { neck: [0.3, 0, 0] });
N.loc(1341, [4.2, 1.6, 0]).rot(1341, [0, 0, headingTo(3, 3)]).pose(1341, { armR: [-2.6, 0, 0.4] }).expr(1341, EXPR.laugh);
N.loc(1476, [4.2, 1.6, 0]).pose(1476, { armR: [-2.6, 0, 0.4] });
N.loc(1477, [5.6, 2.2, 0]).rot(1477, [0, 0, headingTo(1.6, 2.6)]).pose(1477, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });
N.loc(1570, [5.6, 2.2, 0]).pose(1570, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });
N.loc(1571, [4.6, 1.8, 0]).rot(1571, [0, 0, headingTo(2.6, 3.4)]).pose(1571, { armL: [-2.6, 0, -0.7], armR: [-2.6, 0, 0.7] });
N.loc(1680, [4.6, 1.8, 0]).pose(1680, { armL: [-2.6, 0, -0.7], armR: [-2.6, 0, 0.7] });
N.loc(1681, [3.2, 1.4, 0]).rot(1681, [0, 0, 0.2]).pose(1681).expr(1681, EXPR.smile);
N.loc(1762, [3.2, 1.4, 0]).pose(1762, { neck: [-0.45, 0, 0] });
N.loc(1775, [3.2, 1.4, 0.22]).pose(1775, { neck: [0.55, 0, 0], armL: [-2.8, 0, -0.6], armR: [-2.8, 0, 0.6] }).expr(1775, EXPR.laugh);
N.loc(1790, [3.2, 1.4, 0]).pose(1790, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });
N.loc(1804, [3.2, 1.4, 0]).pose(1804, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });

const P = actor(PAKTUA);
P.expr(1, EXPR.smile);
P.loc(1, [7.2, 6.2, 0]).rot(1, [0, 0, 0]).pose(1);
P.loc(244, [7.2, 6.2, 0]).pose(244);
P.loc(245, [7.2, 5.4, 0]).rot(245, [0, 0, 0]).pose(245, { neck: [0.35, 0, 0] }).expr(245, EXPR.sad);
P.loc(485, [7.2, 5.4, 0]).pose(485, { neck: [0.35, 0, 0] });
P.loc(486, [7.2, 6.4, 0]).pose(486).expr(486, EXPR.sleep);
P.loc(561, [7.2, 6.4, 0]).pose(561);
P.expr(562, EXPR.mischief);
P.walk(562, 743, [8.6, 3.4], [1.8, 4.9], { step: 7, amp: 0.35 });
P.loc(743, [1.8, 4.9, 0]).rot(743, [0, 0, headingTo(-1, 0.4)]);
P.loc(744, [0.9, 5.0, 0]).rot(744, [0, 0, 0.45]).pose(744, { hips: [0.55, 0, 0], armL: [-0.9, 0, -0.2], armR: [-1.1, 0, 0.2] });
P.loc(800, [0.9, 5.0, 0]).pose(800, { hips: [0.2, 0, 0], armL: [-0.5, 0, -0.2], armR: [-0.7, 0, 0.2] });
P.loc(846, [0.9, 5.0, 0]).pose(846, { hips: [0.55, 0, 0], armL: [-0.9, 0, -0.2], armR: [-1.1, 0, 0.2] });
P.walk(847, 950, [0.9, 5.0], [-3.4, 5.0], { step: 6, amp: 0.4 });
P.loc(950, [-3.4, 5.0, 0]).rot(950, [0, 0, 0.45]).pose(950, { hips: [0.55, 0, 0], armR: [-1.1, 0, 0.2] });
P.loc(1010, [-3.4, 5.0, 0]).pose(1010, { hips: [0.55, 0, 0], armR: [-1.1, 0, 0.2] });
P.walk(1011, 1056, [-3.4, 5.0], [2.6, 5.0], { step: 6, amp: 0.4 });
P.loc(1057, [3.0, 5.0, 0]).rot(1057, [0, 0, 0.45]).pose(1057, { hips: [0.6, 0, 0], armL: [-1.0, 0, -0.2], armR: [-1.2, 0, 0.2] }).expr(1057, EXPR.smile);
P.loc(1120, [3.0, 5.0, 0]).pose(1120, { hips: [0.6, 0, 0], armL: [-1.0, 0, -0.2], armR: [-1.2, 0, 0.2] });
P.loc(1121, [7.2, 5.6, 0]).rot(1121, [0, 0, 0]).pose(1121, { neck: [0.4, 0, 0] }).expr(1121, EXPR.sad);
P.loc(1340, [7.2, 5.6, 0]).pose(1340, { neck: [0.4, 0, 0] });
P.loc(1341, [7.2, 4.9, 0]).rot(1341, [0, 0, 0]).pose(1341).expr(1341, EXPR.surprised);
P.loc(1476, [7.2, 4.9, 0]).pose(1476);
P.loc(1477, [7.2, 4.9, 0]).pose(1477, { armL: [-2.7, 0, -0.5], armR: [-2.7, 0, 0.5] }).expr(1477, EXPR.laugh);
P.loc(1570, [7.2, 4.9, 0]).pose(1570, { armL: [-2.7, 0, -0.5], armR: [-2.7, 0, 0.5] });
P.loc(1571, [7.2, 5.2, 0]).pose(1571, { armL: [-2.5, 0, -0.8], armR: [-2.5, 0, 0.8] });
P.loc(1680, [7.2, 5.2, 0]).pose(1680, { armL: [-2.5, 0, -0.8], armR: [-2.5, 0, 0.8] });
P.loc(1681, [6.2, 3.4, 0]).rot(1681, [0, 0, -0.2]).pose(1681).expr(1681, EXPR.smile);
P.loc(1762, [6.2, 3.4, 0]).pose(1762, { neck: [-0.45, 0, 0] });
P.loc(1775, [6.2, 3.4, 0.2]).pose(1775, { neck: [0.55, 0, 0], armL: [-2.8, 0, -0.6], armR: [-2.8, 0, 0.6] }).expr(1775, EXPR.laugh);
P.loc(1790, [6.2, 3.4, 0]).pose(1790, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });
P.loc(1804, [6.2, 3.4, 0]).pose(1804, { armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4] });

// ---------------------------------------------------------------- kamera
const cam = cameraCuts(E, [
  { from: 1,    keys: [[1, [0, -15, 13, 0, 5, 0]], [146, [-1.2, -6.2, 2.6, -0.6, 4.6, 1.1]]] },
  { from: 147,  keys: [[147, [-4.4, -2.6, 1.7, -3.4, 5.6, 1.0]], [244, [1.2, -2.4, 1.8, 2.4, 5.8, 1.0]]] },
  { from: 245,  keys: [[245, [3.6, -3.4, 2.0, 7.0, 5.4, 0.9]], [349, [4.4, -2.6, 1.9, 7.2, 5.5, 0.9]]] },
  { from: 350,  keys: [[350, [1.6, -4.6, 0.7, 4.6, 3.4, 1.2]], [485, [2.2, -4.0, 0.8, 5.2, 3.6, 1.2]]] },
  { from: 486,  keys: [[486, [-0.6, -0.4, 1.25, -0.6, 3.4, 1.05]], [561, [-0.6, 0.5, 1.2, -0.6, 3.4, 1.05]]] },
  { from: 562,  keys: [[562, [6.8, -2.2, 1.8, 7.6, 4.0, 0.9]], [743, [0.6, -0.8, 1.6, 1.8, 4.9, 0.9]]] },
  { from: 744,  keys: [[744, [-0.7, 1.6, 1.25, 0.9, 5.0, 0.7]], [846, [-0.4, 2.1, 1.2, 0.9, 5.0, 0.7]]] },
  { from: 847,  keys: [[847, [-0.6, -0.6, 2.2, -1.6, 5.2, 0.8]], [1056, [1.6, -0.4, 2.0, 1.2, 5.2, 0.8]]] },
  { from: 1057, keys: [[1057, [3.0, 2.2, 0.95, 3.0, 5.0, 0.55]], [1120, [3.0, 2.8, 0.9, 3.0, 5.0, 0.55]]] },
  { from: 1121, keys: [[1121, [7.2, 1.4, 1.35, 7.2, 5.6, 0.95]], [1340, [7.2, 2.1, 1.3, 7.2, 5.6, 0.95]]] },
  { from: 1341, keys: [[1341, [0.8, -4.8, 3.2, 4.6, 3.2, 0.9]], [1476, [1.8, -3.8, 2.6, 5.2, 3.4, 0.9]]] },
  { from: 1477, keys: [[1477, [3.4, -3.8, 3.0, 6.6, 4.6, 0.9]], [1570, [4.2, -3.0, 2.7, 6.8, 4.8, 0.9]]] },
  { from: 1571, keys: [[1571, [7.2, -4.5, 5.5, 7.2, 5.4, 0.6]], [1680, [7.2, -7.5, 8.5, 7.2, 5.6, 0.4]]] },
  { from: 1681, keys: [[1681, [4.4, -6.4, 3.4, 4.7, 2.8, 0.9]], [1804, [4.4, -5.6, 3.1, 4.7, 2.8, 0.9]]] },
]);
E.setBlur((f) => (cam.whipping(f) ? 16 : null));

E.overlay((ctx, f, W, H) => {
  if (f < 1778) return;
  const t = Math.min(1, (f - 1778) / 8);
  ctx.save();
  ctx.translate(W / 2, H * 0.24);
  ctx.scale(0.7 + 0.3 * t, 0.7 + 0.3 * t);
  ctx.font = `${Math.round(150 * W / 1080)}px Bangers, sans-serif`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineWidth = 22 * W / 1080; ctx.strokeStyle = '#1E3A1E';
  ctx.strokeText('TERIMA KASIH!', 0, 0);
  ctx.fillStyle = '#FFD93D';
  ctx.fillText('TERIMA KASIH!', 0, 0);
  ctx.restore();
});

const easeOut = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.pow(1 - t, 3));
function setFrame(f) {
  N.apply(f, AV);
  P.apply(f, AV);
  crowd.apply(f);
  queue.apply(f);
  const night = f >= 486 && f < 1341;
  for (const c of crowd.people) c.P.root.visible = !night;
  for (const c of queue.people) c.P.root.visible = f >= 1341;
  sky.setTime(night ? 'night' : 'day');
  hemi.intensity = 0.75 * (night ? 0.35 : 1);
  sun.intensity = 3.0 * (night ? 0.22 : 1);
  for (const fl of flowers) {
    const t = easeOut((f - fl.birth) / 14);
    const pop = t > 0 && t < 1 ? 1 + 0.35 * Math.sin(t * PI) : 1;
    fl.g.scale.setScalar(Math.max(0.0001, t * pop * fl.big));
    fl.g.rotation.z = 0.05 * Math.sin(f * 0.06 + fl.birth);
  }
  const carrying = f >= 562 && f < 1121;
  shovel.visible = carrying; sack.visible = carrying;
  if (carrying) {
    const p = PAKTUA.root.position;
    shovel.position.set(p.x + 0.42, p.y - 0.1, 0.05);
    shovel.rotation.z = 0.5;
    sack.position.set(p.x - 0.45, p.y + 0.15, 0.3);
  }
  cam(f);
}
createCinematic(E, { sky, relief: 1.5, env: 0.6, plastic: 0.38, fog: 0.004 });
E.start({
  first: 1, last: 1804, label: 'Terima Kasih Menumbuhkan Bunga', setFrame,
  chapters: [
    { f: 1, title: 'Aturan kota' }, { f: 147, title: 'Rumah paling berbunga' },
    { f: 245, title: 'Halaman Pak Tua' }, { f: 350, title: 'Dicemooh warga' },
    { f: 486, title: 'Tidak bisa tidur' }, { f: 562, title: 'Mengendap-endap' },
    { f: 744, title: 'Twist: dia yang menanam' }, { f: 847, title: 'Setiap malam' },
    { f: 1057, title: 'Satu bunga, satu terima kasih' }, { f: 1121, title: 'Untuk dirinya: kosong' },
    { f: 1341, title: 'Antrean pagi' }, { f: 1477, title: 'Terima kasih, Pak Tua!' },
    { f: 1571, title: 'Taman terbesar' }, { f: 1681, title: 'Bersin bersamaan' },
  ],
});
