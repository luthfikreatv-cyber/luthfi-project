// scene.js: the worked example. "Max Phase Through", shot S01 (frames 1-123 at 30 fps, 4.1 s):
// an alarm rings, Max sits up, glows blue, phases down through his bed and the floor and lands in the kitchen.
// Copy this file per project (or per shot) and change the set, the cast and the keys.
import { createEngine, PI, num } from './lib/engine.js';
import { createKit } from './lib/kit.js';
import { createAvatarKit, S, EXPR } from './lib/avatar.js';
import { actor, track, at, cameraCuts, createRipples } from './lib/anim.js';
import * as CT from './lib/codetex.js';
import { createCinematic } from './lib/cinematic.js';

const E = createEngine({ width: 1080, height: 1920, fps: 30, lens: 36, sky: '#A9D6FF' });
const { mat, box } = createKit(E);
const AV = createAvatarKit(E);

// Textures: code-drawn by default. To use image files instead (made with an image model), pass a path:
// e.g. wallpaper: 'textures/wall_bedroom.png'. Same slots, same sizes (references/textures.md).
const TX = {
  wood: CT.woodPlanks(), wallBed: CT.wallpaperStars(), wallKit: CT.tiles(), brick: CT.bricks(), quilt: CT.quilt(),
};

// ================================================================ the house: three floors in a cut-away
const Wd = 2.6, D = 3.0, T = 0.2, RH = 2.4, BASE = { bed: 2.6, kit: 0.0, bas: -2.4 };
const slab = mat('slab', { color: '#E9DCC6', rough: 0.8 });
const wood = mat('floorwood', { map: TX.wood, tile: 0.9 });
const concrete = mat('concrete', { color: '#9C9893', rough: 0.9 });
const wallBed = mat('wall_bed', { map: TX.wallBed, tile: 0.8 });
const wallKit = mat('wall_kit', { map: TX.wallKit, tile: 1.2 });
const wallPaint = mat('wall_paint', { color: '#FFF4DE', rough: 0.8 });
const brick = mat('brick', { map: TX.brick, tile: 0.9 });
for (const [lvl, z0] of Object.entries(BASE)) {
  box('floor_' + lvl, [2 * Wd, D, T], [0, D / 2, z0 - T / 2], { bed: wood, kit: wood, bas: concrete }[lvl], 0);
  const wm = { bed: wallBed, kit: wallKit, bas: brick }[lvl];
  box('back_' + lvl, [2 * Wd + 0.4, T, RH], [0, D + T / 2, z0 + RH / 2], wm, 0);
  for (const sx of [1, -1]) box('side_' + lvl, [T, D, RH], [sx * (Wd + T / 2), D / 2, z0 + RH / 2], wm, 0);
}
box('roofslab', [2 * Wd + 0.4, D + 0.2, T], [0, D / 2, BASE.bed + RH + T / 2], slab, 0);
for (const z0 of Object.values(BASE)) box('cut', [2 * Wd + 0.4, 0.06, T + 0.02], [0, -0.03, z0 - T / 2], slab, 0);
box('kit_upper', [2 * Wd + 0.01, T * 0.98, 0.9], [0, D + T / 2 - 0.005, BASE.kit + RH - 0.45], wallPaint, 0);
// bedroom
const zb = BASE.bed;
const woodDark = mat('wood_dark', { color: '#8A5A36', rough: 0.55 });
const white = mat('white', { color: '#F4F1EA', rough: 0.7 });
const blanket = mat('blanket', { map: TX.quilt, tile: 1.4, rough: 0.8 });
box('bed_frame', [1.95, 1.05, 0.28], [-1.3, 1.35, zb + 0.14], woodDark, 0.03);
box('bed_mattress', [1.88, 0.98, 0.17], [-1.3, 1.35, zb + 0.365], white, 0.05);
box('bed_blanket', [1.2, 1.02, 0.07], [-0.95, 1.35, zb + 0.47], blanket, 0.03);
box('bed_pillow', [0.38, 0.7, 0.13], [-2.0, 1.35, zb + 0.5], white, 0.06);
box('bed_head', [0.08, 1.05, 0.75], [-2.3, 1.35, zb + 0.4], woodDark, 0.02);
box('night_stand', [0.42, 0.42, 0.5], [-2.25, 2.55, zb + 0.25], woodDark, 0.02);
const red = mat('red', { color: '#E84545', rough: 0.4 });
const clock = box('alarm_clock', [0.2, 0.12, 0.16], [-2.25, 2.5, zb + 0.58], red, 0.03);
box('alarm_face', [0.13, 0.01, 0.1], [-2.25, 2.435, zb + 0.585], mat('clockface', { color: '#FFFFFF', rough: 0.3, emit: 0.3 }), 0.005);
for (const sx of [-0.07, 0.07]) box('alarm_bell', [0.06, 0.06, 0.05], [-2.25 + sx, 2.5, zb + 0.68], red, 0.02);
const sky = mat('window_sky', { color: '#BFE3FF', rough: 1.0, emit: 2.2 });
const frameM = mat('frame', { color: '#FFFFFF', rough: 0.4 });
for (const [lvl, wx] of [['bed', 0.7], ['kit', -1.0]]) {
  const z0 = BASE[lvl];
  box('window_glass_' + lvl, [1.1, 0.03, 0.9], [wx, D - 0.005, z0 + 1.45], sky, 0, false);
  for (const [sx, sz, dx, dz] of [[1.22, 0.07, 0, 0.485], [1.22, 0.07, 0, -0.485], [0.07, 1.0, 0.585, 0], [0.07, 1.0, -0.585, 0],
    [0.05, 0.95, 0, 0], [1.15, 0.05, 0, 0]]) box('window_frame', [sx, 0.06, sz], [wx + dx, D - 0.03, z0 + 1.45 + dz], frameM, 0.01);
}
const curtain = mat('curtain', { color: '#FFD166', rough: 0.9 });
for (const sx of [-0.75, 0.75]) box('curtain', [0.28, 0.05, 1.25], [0.7 + sx, D - 0.08, zb + 1.35], curtain, 0.03);
box('desk', [1.0, 0.55, 0.06], [1.7, 2.6, zb + 0.72], woodDark, 0.015);
for (const dx of [-0.45, 0.45]) box('desk_leg', [0.06, 0.5, 0.72], [1.7 + dx, 2.6, zb + 0.36], woodDark, 0.01);
box('rug', [1.6, 1.2, 0.02], [0.6, 1.3, zb + 0.01], mat('rug', { color: '#FF8FA3', rough: 0.95 }), 0.01);
[[1.3, '#FFC93C'], [1.55, '#4D96FF'], [1.42, '#6BCB77']].forEach(([x, c], i) =>
  box('toy_block' + i, [0.18, 0.18, 0.18], [x, 1.0 + i * 0.12, zb + 0.09 + (i === 2 ? 0.18 : 0)], mat('toy' + i, { color: c, rough: 0.4 }), 0.02));
// kitchen
const zk = BASE.kit, CHAIR_X = 0.05;
const cab = mat('cabinet', { color: '#7FB7E0', rough: 0.5 });
box('counter_base', [2.2, 0.62, 0.88], [1.45, D - 0.31, zk + 0.44], cab, 0.015);
box('counter_top', [2.26, 0.66, 0.05], [1.45, D - 0.31, zk + 0.905], mat('counter', { color: '#F7F7F2', rough: 0.35 }), 0.01);
box('upper_cab', [1.5, 0.35, 0.6], [1.1, D - 0.18, zk + 1.85], cab, 0.015);
const fridge = mat('fridge', { color: '#EAF2F8', rough: 0.25 });
box('fridge', [0.72, 0.7, 1.9], [2.15, D - 0.38, zk + 0.95], fridge, 0.04);
box('table_top', [1.25, 0.85, 0.06], [0.9, 1.25, zk + 0.74], woodDark, 0.015);
for (const dx of [-0.55, 0.55]) for (const dy of [-0.35, 0.35]) box('table_leg', [0.07, 0.07, 0.72], [0.9 + dx, 1.25 + dy, zk + 0.36], woodDark, 0.01);
const chair = mat('chair', { color: '#F29E4C', rough: 0.5 });
box('chair_seat', [0.48, 0.48, 0.06], [CHAIR_X, 1.25, zk + 0.45], chair, 0.015);
box('chair_back', [0.06, 0.48, 0.5], [CHAIR_X - 0.21, 1.25, zk + 0.72], chair, 0.015);
for (const dx of [-0.2, 0.2]) for (const dy of [-0.2, 0.2]) box('chair_leg', [0.05, 0.05, 0.45], [CHAIR_X + dx, 1.25 + dy, zk + 0.22], chair, 0.008);
box('chair2_seat', [0.48, 0.48, 0.06], [1.75, 1.25, zk + 0.45], chair, 0.015);
box('bowl', [0.2, 0.2, 0.08], [0.55, 1.15, zk + 0.81], mat('bowl', { color: '#FFFFFF', rough: 0.25 }), 0.03);
box('spoon', [0.16, 0.03, 0.015], [0.42, 0.98, zk + 0.78], mat('metal', { color: '#D9DEE3', rough: 0.2 }), 0.005);
box('pendant_cord', [0.01, 0.01, 0.55], [0.9, 1.25, zk + 2.1], woodDark, 0);
box('pendant_shade', [0.3, 0.3, 0.16], [0.9, 1.25, zk + 1.75], mat('shade', { color: '#FFE8A3', rough: 0.6, emit: 1.5 }), 0.05);
// basement
const zs = BASE.bas;
const cardboard = mat('cardboard', { color: '#C99A5B', rough: 0.85 }), tape = mat('tape', { color: '#E8D8A8', rough: 0.6 });
[[CHAIR_X, 1.25, 0.3, 0.6], [CHAIR_X + 0.15, 1.3, 0.85, 0.5], [CHAIR_X - 0.6, 1.5, 0.25, 0.5]].forEach(([x, y, z, s], i) => {
  box('box' + i, [s, s, s], [x, y, zs + z], cardboard, 0.02);
  box('box_tape' + i, [s + 0.005, 0.1, s + 0.005], [x, y, zs + z], tape, 0.01);
});
box('washer', [0.7, 0.65, 0.85], [1.9, D - 0.4, zs + 0.43], fridge, 0.04);
box('washer_door', [0.42, 0.02, 0.42], [1.9, D - 0.73, zs + 0.5], mat('glass', { color: '#6C8FAF', rough: 0.1 }), 0.1);
box('shelf', [1.0, 0.4, 1.6], [-1.9, D - 0.25, zs + 0.8], woodDark, 0.01);
[-2.2, -1.9, -1.6].forEach((x, i) => box('can' + i, [0.18, 0.18, 0.22], [x, D - 0.25, zs + 1.0],
  mat('can' + i, { color: ['#4D96FF', '#FF6B6B', '#6BCB77'][i] }), 0.02));
box('bulb', [0.1, 0.1, 0.12], [0.0, 1.4, zs + 2.1], mat('bulb', { color: '#FFD89A', rough: 0.6, emit: 6.0 }), 0.04);

// ================================================================ cast
const MAX = AV.buildAvatar('Max', {
  outfit: { front: CT.hoodieFront({ badge: 'bolt', badgeColor: '#C9480E' }), back: CT.hoodieBack(), sleeve: CT.sleeve(), leg: CT.jeansSneakers() },
  faces: CT.faceSheet(), skin: '#E8B48C', hair: '#4A2E1C', hairStyle: 'messy', scale: 0.92,
});

// ================================================================ lights
E.lights.hemi('#A9D6FF', '#EEF0F2', 0.6);
E.lights.sun({ target: [0, 1.5, 1.2], euler: [55, 15, -25], intensity: 2.6 });
const CEIL = num('ceil', 6.5), FILL = num('fill', 1.4), BOUNCE = num('bounce', 1.0);
for (const [z0, col, k] of [[BASE.bed, [1.0, 0.95, 0.88], 1], [BASE.kit, [1.0, 0.94, 0.85], 1], [BASE.bas, [1.0, 0.82, 0.6], 160 / 260]])
  E.lights.area([0, 1.5, z0 + RH - 0.05], [0, 1.5, z0], CEIL * k, 3.6, 2.2, col);         // ceiling panel per floor
E.lights.area([0, -4.0, 1.5], [0, 1.5, 1.0], FILL, 6, 6, [0.92, 0.96, 1.0]);              // soft front fill
for (const [z0, col] of [[BASE.bed, [0.86, 0.93, 1.0]], [BASE.kit, [0.94, 0.98, 0.95]], [BASE.bas, [1.0, 0.92, 0.84]]])
  E.lights.area([0, 1.5, z0 + 0.03], [0, 1.5, z0 + RH], BOUNCE, 4.6, 2.6, col);           // floor bounce (fake GI)

// ================================================================ animation (frame numbers at 30 fps, frame 1 = 0.00 s)
const sc = MAX.scale, MATTRESS_TOP = zb + 0.455, HIPS_H = 2 * S * sc, LIE_Z = (S / 2) * sc;
const lieLoc = (hx, y, z) => [hx + 5.25 * S * sc, y, z + LIE_Z];        // root of a body lying on its back
const LIE = [-PI / 2, 0, PI / 2];
const sitRoot = [-1.75, 1.35, MATTRESS_TOP - 0.02 - (HIPS_H - (S / 2) * sc)];
const land = lieLoc(-2.35, 1.35, 0.0);
const A = actor(MAX);
A.loc(1, lieLoc(-2.12, 1.35, MATTRESS_TOP - 0.02)).loc(34, lieLoc(-2.12, 1.35, MATTRESS_TOP - 0.02)).loc(44, sitRoot).loc(62, sitRoot);
A.rot(1, LIE).rot(34, LIE).rot(44, [0, 0, PI / 2]);
for (const [f, z] of [[66, sitRoot[2]], [74, sitRoot[2] - 0.35], [82, sitRoot[2] - 1.15], [90, sitRoot[2] - 2.25], [96, 0.75]]) {
  A.loc(f, [-1.6, 1.35, z]);                                             // the fall speeds up: 0.35, 0.8, 1.1 m per 8 frames
  A.rot(f, [(-(f - 66) / 30) * (PI / 2) * 0.9, 0, PI / 2]);               // tips backwards as he falls
}
A.loc(102, land).loc(106, [land[0], land[1], land[2] + 0.06]).loc(110, land).loc(124, land);   // lands, small bounce
A.rot(102, LIE).rot(124, LIE);
const legsSit = { legL: [-PI / 2, 0, 0], legR: [-PI / 2, 0, 0] };
A.pose(1).pose(34);
A.pose(44, { ...legsSit, armL: [-0.3, 0, -0.2], armR: [-2.6, 0, 0.3] });                    // sits up, stretches
A.pose(54, { ...legsSit, armL: [-0.3, 0, -0.2], armR: [-0.4, 0, 0.1], neck: [0.1, 0, -0.3] });
A.pose(66, { ...legsSit, armL: [-2.9, 0, -0.4], armR: [-2.9, 0, 0.4], neck: [-0.2, 0, 0] });  // arms up as he drops
A.pose(102, { armL: [-0.6, 0, -0.6], armR: [-0.6, 0, 0.6], legL: [0, 0, 0.2], legR: [0, 0, -0.2] });
A.pose(124, { armL: [-1.6, 0, -0.15], armR: [-1.6, 0, 0.15] });
A.phase(1, 0).phase(60, 0).phase(66, 1);
for (let f = 124; f < 199; f += 6) A.phase(f, 0.85 + 0.15 * Math.sin(f * 0.5));             // flickers while on the floor
A.expr(1, EXPR.sleep).expr(40, EXPR.smile).expr(64, EXPR.scared).expr(102, EXPR.surprised);

const clockKeys = [];
for (let f = 1; f < 34; f += 2) clockKeys.push([f, Math.floor(f / 2) % 2 ? 0.18 : -0.18]);   // ringing wobble
clockKeys.push([35, 0]);
const clockTr = track(clockKeys);

const RIP = createRipples(E);
RIP.add(69, [-1.6, 1.35, MATTRESS_TOP + 0.02], null, 0.7);          // through the mattress
RIP.add(80, [-1.6, 1.35, zb + 0.005], null, 0.75);                  // through the bedroom floor
RIP.add(83, [-1.6, 1.35, zb - 0.205], [PI, 0, 0], 0.75);            // out of the kitchen ceiling (facing down)

// camera: [px, py, pz, tx, ty, tz] in set coordinates; one shot here, so a single entry
const cam = cameraCuts(E, [
  { from: 1, keys: [[1, [-1.35, -3.0, 3.4, -1.35, 1.35, 3.2]], [60, [-1.35, -2.8, 3.35, -1.4, 1.35, 3.12]],
    [96, [-1.45, -3.0, 1.6, -1.55, 1.35, 1.35]], [123, [-1.5, -2.8, 1.3, -1.65, 1.35, 1.0]]] },
]);

function setFrame(f) {
  A.apply(f, AV);
  clock.rotation.set(0, 0, at(clockTr, f));
  RIP.apply(f);
  cam(f);
}
// toy-realism layer (depth of field, sky reflections, relief, toy plastic, haze); ?look=flat turns it off
createCinematic(E);
E.start({
  first: 1, last: 123, label: 'S01', setFrame,
  extra: { portrait: (f, expr) => { setFrame(f); if (expr !== undefined) AV.setExpr(MAX, expr); AV.portrait(MAX); }, CT },
});
