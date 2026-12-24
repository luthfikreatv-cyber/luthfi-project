# Sets and lighting

## Set coordinates

All set pieces, characters and camera keys use Z-up set coordinates: x to the right, y away from the front (into the
set), z up. A character with root rotation 0 faces -y, toward a camera placed at negative y. Everything is added to
`engine.SET`, which turns them into three.js space; `b2t(x, y, z)` converts one point if you need it.

## Building blocks (`lib/kit.js`)

```js
const { mat, box } = createKit(E);
const wood = mat('floorwood', { map: CT.woodPlanks(), tile: 0.9 });       // textured, 0.9 repeats per metre
const red  = mat('red', { color: '#E84545', rough: 0.4 });                 // plain colour
const lamp = mat('lamp', { color: '#FFE8A3', rough: 0.6, emit: 1.5 });     // glows in its own colour
box('table_top', [1.25, 0.85, 0.06], [0.9, 1.25, 0.74], wood, 0.015);      // name, [w, d, h], centre, mat, bevel
```

- Everything is a box. Bevel 0.01-0.05 m on furniture (rounded toy edges catch light), 0 on walls and floors.
- Textured blocks use box projection, so a 1 m shelf and a 5 m wall show the same plank or tile size.
- Props worth having: bed (frame, mattress, blanket, pillow, headboard), desk, chair, table, counter + cabinets, fridge,
  shelf with cans, boxes with tape, rug, toy blocks, window (emissive sky glass + white frame bars), curtains, lamp.
- Proportions for blocky characters (they are 1.2-1.3 m tall): seats 0.45 m, tables 0.74 m, counters 0.9 m, doors
  2.0 x 0.9 m, room height 2.4 m.

## Towns: buildings and street dressing (`lib/buildings.js`)

Design the place from the story first, the same way as the characters: where and when it is (a suburb, a city block,
a seaside village, a market town, a snowy hill town, a school, another country or era) decides the buildings, the
roofs, the colours and the props. Nothing in the starter is a look to copy. Two rules for every outdoor set:

1. **Real roofs.** Blocky does not mean box houses with a flat lid. Houses get pitched roofs (gable, hip, shed) with
   an overhang, shingles or clay tiles, trim, framed windows, doors with frames and steps. Flat roofs are for shops,
   flats and offices, and then with a parapet, an awning and a sign.
2. **Never an empty street.** A frame reads as a place when it has three layers: props in the foreground (a bush, a
   mailbox, a lamp, a fence, a car, a bin), the buildings in the middle, and trees, a hill, a tower or the sky behind.
   Add life that moves: chimney smoke, snow, falling leaves, flags, lit windows at night, extras. Keep the paths
   actors walk, the doors they use and the camera's lines clear (`avoid` circles).

```js
const B = createBuildings(E);
const h = B.house({ at: [x, y, 0], rot: 0, w: 3.6, d: 3.2, floors: 2, base: 0.25,
  walls: 'siding' | 'brick' | 'stucco' | 'plain', wall: '#E9D6B4', trim: '#F4F1EA',
  roof: 'gable' | 'hip' | 'shed' | 'flat', ridge: 'x' (gables on the sides) | 'y' (gable faces the street),
  pitch: 0.6, overhang: 0.28, roofLook: 'shingles' | 'tiles' | 'plain', roofColor: '#5B6B7A', snow: false,
  door: { x, color, glass } | false, steps, porch: true | { depth, w, roof, rail },
  windows: { x: [offsets] | count, shutters, box }, sideWindows: true, lit: true | false | material,
  chimney: true | { x, y, color }, shopfront: { color }, awning: { colors, depth }, sign: canvas, signW, signH });
h.userData.door;          // doorstep in set coordinates (for actors)
B.smoke(h.userData.chimneyTop);   // returns update(f): call it in setFrame
```

Props, each with `snow: true` where it makes sense: `tree({ kind: 'round' | 'pine' | 'bare', h })`, `bush`,
`fence({ from, to, z, kind: 'picket' | 'rail' })`, `mailbox`, `lamp({ glow })`, `bench`, `bin`, `hydrant`, `car`,
`snowman`, `pot`. `dress({ area, items: { bush: 8, mailbox: 3, pine: 5, ... }, seed, avoid, snow })` scatters them
without overlaps. For lit windows that switch off by day, pass your own emissive material as `lit` and change its
`emissiveIntensity` in your day / night function (or use `B.windowLit`).

`street.js` in the starter shows every option on one street (`?snow=1` for winter). Pick from it; do not reuse its
row of houses as is.

## Sky (`lib/sky.js`)

**The sky is never a flat colour.** An empty sky reads as unfinished as an empty street. Every outdoor film gets a
gradient dome and drifting clouds; at night also stars and a moon with a soft glow; at dusk warm clouds and a few
stars. All in code, no images.

```js
import { createSky } from './lib/sky.js';
const sky = createSky(E, { time: 'night', clouds: 22, size: [22, 44], seed: 3,
                           moon: { dir: [-16, 80, 30], size: 2.1 } });   // dir = a direction in set coordinates
sky.setTime(day ? 'day' : 'night');   // 'day' | 'dusk' | 'night' | 'overcast', or { top, horizon, cloudTop, ... }
```

| option | default | what it does |
|---|---|---|
| `time` | `'day'` | palette: dome top and horizon colours, cloud top and bottom, stars, moon, sun |
| `clouds`, `size`, `height`, `dist` | 22, [22, 44] m, [14, 50] m, [110, 165] m | how many puffy clouds, how wide, how high, how far |
| `drift` | 1.2 m/s | sideways drift (each cloud a little faster or slower) |
| `stars`, `starSize` | 700, 2.6 px | night stars, twinkling slowly |
| `moon`, `sun` | moon on / sun off | `{ dir, size (degrees), color, glow, halo, haloSize }`; `moon: false` hides it |
| `seed` | 3 | another seed = other clouds |

- The sky follows the camera, so it never ends behind a hill and the far plane never cuts it. The engine updates it
  after the scene's `setFrame` (`E.afterFrame`), so cuts, exports and motion-blur sub-frames all match.
- Clouds are spread around the whole horizon (stratified), so every camera direction has some, and they always pass
  in front of the moon. Keep the moon's direction the same in every shot of one place.
- Choose the time from the story (a midnight story is a night sky, a school morning is day); switch it per shot
  with `setTime`. Rooms seen through a window show the same sky.
- Low cameras looking up and wide shots show the most sky: check one still per such shot for at least one cloud.

## Toy-realism layer (`lib/cinematic.js`)

Every scene uses it: the last line before `E.start()` is `createCinematic(E, { sky })` (indoor scenes without a sky:
`createCinematic(E)`). It keeps the blocky toy style and makes it feel like a modern game or a CG film:

| part | what it does | URL override (tests) |
|---|---|---|
| depth of field | focus = the distance to the camera's aim target, read every frame; blur grows in close-ups and fades out in wide shots, like a real lens | `?dof=0`, `?aperture=0.0004`, `?maxblur=0.01` |
| sky reflections | an environment map built from the sky palette (a neutral warm-grey room indoors), so plastic, glass and cars pick up the sky | `?env=0.45` |
| relief | normal maps computed from the tiled code textures (bricks, wood, siding, shingles, tiles, wallpaper); posters and faces stay flat | `?relief=1` |
| toy plastic | avatar materials (tagged `userData.avatar` by `lib/avatar.js`) get a glossier finish | `?plastic=0.42` |
| haze | distance fog in the horizon colour, outdoor scenes only, thinner by day | `?fog=0.005` |

`?look=flat` turns the whole layer off, to compare. **No bloom and no colour grading**: both were tried on a film and
rejected (bloom made windows and bright rooms glare, a grade changes the look of every scene). Keep the light recipe
above as the base and let this layer add depth and material, not colour.

- It follows `sky.setTime()`: day / night switches change the reflections and the haze colour too.
- Call it after the set and the cast exist: relief and plastic are applied to the materials present at that moment.
- Cost: one extra depth pass for the depth of field; the preview stays real-time on a GPU.

## Cut-away rooms (the Max house)

A doll-house section: back wall and side walls, no front wall, floors stacked (bedroom z = 2.6, kitchen z = 0,
basement z = -2.4), each floor a 0.2 m slab with a cream edge strip along the cut. A camera at the front sees two rooms
at once, which makes falls between floors readable in one shot.

## Lighting recipe (matches Blender EEVEE "AgX Punchy" without GI)

| light | setting |
|---|---|
| hemisphere | sky `#A9D6FF`, ground `#EEF0F2`, 0.6 |
| sun | 2.6, warm (1.0, 0.95, 0.86), rotation (55, 15, -25) deg, 4096 shadow map, soft PCF shadows |
| ceiling panels | one RectAreaLight per room, 3.6 x 2.2 m just under the ceiling, 6.5 (basement x0.6, warmer) |
| front fill | 6 x 6 m panel 4 m in front, 1.4, cool white |
| floor bounce | one panel per room on the floor facing up, 4.6 x 2.6 m, 1.0, tinted like the room (stands in for GI on ceilings) |
| tone map | AgX, exposure 0.8 |
| grade | saturation 1.45, contrast 1.12 after tone mapping (AgX desaturates; the older 1.25 / 1.06 with exposure 0.68 read dull and grey) |
| AO | GTAO radius 0.35 m, 16 samples, full blend |

Tuning: every value can be overridden in the URL (`?exp=0.6&sat=1.3&ceil=5&bounce=1.5&ao=0.8`) for quick variants;
write the chosen values back into the scene. Measured against the Blender render of the same shot (mean RGB of walls,
floors and ceilings), this recipe lands within about 5-10%. Ceilings come out slightly warmer than Blender's grey-blue.

Outdoor sets: raise the hemisphere to 0.9 with a green-brown ground colour, sun 3.0, drop the ceiling and bounce panels,
add a large ground plane and a sky from `lib/sky.js` (never a flat colour); fog (`scene.fog`) for depth.

## Look rules

- Saturated toy colours, bright and even; no dark corners. If a room reads dark, raise its ceiling panel first.
- Windows glow (emissive) instead of real outside light.
- Keep the camera inside the cut-away: never show the missing front wall's edge or the slab ends.
