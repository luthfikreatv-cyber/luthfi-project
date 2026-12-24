// lineup.js: cast check. Every character of a project side by side on a plain floor, slowly turning, so the
// outfits, hair, proportions and faces can be compared before any shot is animated.
// Open http://localhost:8800/?scene=lineup.js   (frames 1-120: one full turn; mp.portrait(i, expr) for faces)
import { createEngine, PI } from './lib/engine.js';
import { createKit } from './lib/kit.js';
import { createAvatarKit, EXPR } from './lib/avatar.js';
import { actor } from './lib/anim.js';
import * as CT from './lib/codetex.js';
import { createCinematic } from './lib/cinematic.js';

const E = createEngine({ width: 1920, height: 1080, lens: 50, sky: '#CFE8FF' });   // landscape: a check sheet, not a shot
const { mat, box } = createKit(E);
const AV = createAvatarKit(E);

box('floor', [8, 6, 0.1], [0, 1, -0.05], mat('floor', { map: CT.woodPlanks(), tile: 0.9 }), 0);
box('wall', [8, 0.1, 4], [0, 2.2, 2], mat('wall', { color: '#EAF3FB', rough: 0.9 }), 0);

// The cast: one entry per character, each designed for its story (hairdo, face, colours, patch). Max is the
// worked example's hero: never copy his look (messy hair, orange hoodie, bolt patch) onto a new character.
const CAST = [
  { name: 'Max', skin: '#E8B48C', hair: '#4A2E1C', hairStyle: 'messy', scale: 0.92,
    outfit: { front: CT.hoodieFront({ badge: 'bolt', badgeColor: '#C9480E' }), back: CT.hoodieBack(), sleeve: CT.sleeve(), leg: CT.jeansSneakers() } },
  { name: 'Lily', skin: '#C98E64', scale: 0.9, face: { eyes: 'wide', lashes: true, blush: true },
    hair: { color: '#1E1612', back: 'shoulder', sides: 'long', fringe: 'curtain', tie: 'pigtails' },
    outfit: { front: CT.tshirt({ color: '#9B6BFF', graphic: 'star' }), back: CT.tshirt({ color: '#9B6BFF', graphic: 'none' }),
              sleeve: CT.sleeve({ color: '#9B6BFF' }), leg: CT.jeansSneakers({ denim: '#2C3E66', stripe: '#9B6BFF' }) } },
  { name: 'Sam', skin: '#F2C9A5', scale: 0.94, face: { eyes: 'round', brows: 'thick', freckles: true, glasses: 'square' },
    hair: { color: '#D9A441', back: 'short', fringe: 'none', top: 'curly', volume: 1.1 },
    outfit: { front: CT.hoodieFront({ color: '#2FA36B', badge: 'star', badgeColor: '#1C7A4E' }), back: CT.hoodieBack({ color: '#2FA36B' }),
              sleeve: CT.sleeve({ color: '#2FA36B' }), leg: CT.jeansSneakers({ denim: '#5B5F66', stripe: '#2FA36B' }) } },
  { name: 'Mom', skin: '#E0A982', scale: 1.15, face: { eyes: 'oval', brows: 'thin', lashes: true },
    hair: { color: '#6B3B22', back: 'neck', sides: 'short', fringe: 'side', part: -1, tie: 'ponytail', length: 1.2 },
    outfit: { front: CT.tshirt({ color: '#F26D8F', graphic: 'none' }), back: CT.tshirt({ color: '#F26D8F', graphic: 'none' }),
              sleeve: CT.sleeve({ color: '#F26D8F' }), leg: CT.jeansSneakers({ denim: '#3A4E7A', shoe: '#FFFFFF', stripe: '#F26D8F' }) } },
];
const actors = CAST.map((c, i) => {
  const P = AV.buildAvatar(c.name, { ...c, faces: CT.faceSheet(c.face || {}) });
  const x = (i - (CAST.length - 1) / 2) * 1.1;
  return actor(P).loc(1, [x, 0, 0]).rot(1, [0, 0, 0]).rot(120, [0, 0, 2 * PI]).expr(1, i % 2 ? EXPR.laugh : EXPR.smile)
    .pose(1, { armL: [0, 0, -0.12], armR: [0, 0, 0.12] });
});
for (const a of actors) a.build().rot.mode = 'linear';        // steady turn

E.lights.hemi('#CFE8FF', '#F2EEE8', 0.7);
E.lights.sun({ target: [0, 0.5, 1], intensity: 2.4, size: 5 });
E.lights.area([0, -4, 2.5], [0, 0.5, 1], 2.0, 8, 5, [1, 0.98, 0.95]);

const span = (CAST.length - 1) * 1.1;
function setFrame(f) {
  for (const a of actors) a.apply(f, AV);
  E.aim([0, -1.6 - span * 0.9, 1.2], [0, 0.3, 0.62]);
}
// toy-realism layer (depth of field, sky reflections, relief, toy plastic, haze); ?look=flat turns it off
createCinematic(E);
E.start({
  first: 1, last: 120, label: 'lineup', setFrame,
  extra: { portrait: (i, expr) => { setFrame(1); if (expr !== undefined) AV.setExpr(actors[i].P, expr); AV.portrait(actors[i].P); } },
});
