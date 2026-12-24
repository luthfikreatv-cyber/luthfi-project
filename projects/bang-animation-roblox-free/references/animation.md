# Animation: timing on the narration, keys, poses, effects, camera

## Frames and timing

- 30 fps. **Frame 1 = 0.00 s**, frame f = (f - 1) / 30 s. A 38 s Short is frames 1-1140.
- Run `scripts/word_times.py audio/narration.mp3 --out audio/words.json`, fix misheard words by hand (keep the times).
- Shot boundaries go on word starts: frame = round(word.s * 30) + 1. The big action of a shot lands on its keyword
  ("fell" -> the fall starts, "Gone" -> the spoon vanishes), the reaction 6-12 frames later.
- Write `shots.json` before animating (example: `assets/starter/shots.example.json`):
  `{"id": "S03", "f0": 199, "f1": 249, "vo": "Lunch line? Skipped.", "action": "...", "cam": "..."}`.
- Give the preview player readable chapters: either a `title` on each shot, or a separate list
  `"chapters": [{"f": 1, "title": "Alarm rings"}, {"f": 34, "title": "Max sits up"}, ...]` (one per story beat,
  4-10 for a Short).

## Tracks (`lib/anim.js`)

`track(keys, mode)` with keys `[[frame, value or [values]], ...]`; `at(track, f)` reads any fractional frame.
Modes: `bezier` (default, Blender auto-clamped: smooth, flat at the ends and at every peak, no overshoot), `linear`,
`constant` (holds the value; used for expressions and on/off states).

## Actor API

```js
const A = actor(P)
  .loc(1, [x, y, z]).rot(1, [rx, ry, rz])            // root, set coordinates; z = floor height under the feet
  .pose(44, { armL: [-0.3, 0, -0.2], armR: [-2.6, 0, 0.3], legL: [-PI/2, 0, 0], legR: [-PI/2, 0, 0] })
  .walk(60, 96, [-1.5, 1], [1.5, 1], { step: 5, amp: 0.55 })
  .phase(60, 0).phase(66, 1)                          // 0 solid -> 1 see-through blue glow
  .expr(1, EXPR.sleep).expr(40, EXPR.smile);
// every frame: A.apply(f, AV)
```

`pose()` sets all six parts at that frame; any part not named returns to `[0, 0, 0]`, so each pose is complete and
poses never leak into the next one. Hold a pose by repeating it at a later frame.

### Pose table (radians, `[x, y, z]`, applied x first, then y, then z)

Signs: negative x swings an arm or leg forward (toward -y) and tips the head up; positive x tips the head down and
leans the hips forward; z turns a part toward the character's left (+x).

| pose | values |
|---|---|
| arm forward (point, hold) | `armR: [-1.6, 0, 0.15]` |
| arm straight up (cheer, stretch) | `armR: [-2.9, 0, 0.4]` (left: `[-2.9, 0, -0.4]`) |
| arms out to the sides (T, surprise) | `armL: [0, -1.4, 0], armR: [0, 1.4, 0]` |
| wave | alternate `armR: [-2.6, 0, 0.3]` and `[-2.6, 0, 0.7]` every 6 frames |
| hug | `armL: [-1.45, 0, -0.45], armR: [-1.45, 0, 0.45]` |
| sit (on a seat 0.45 m high) | `legL: [-PI/2, 0, 0], legR: [-PI/2, 0, 0]`, root z so the hips rest on the seat |
| lie on the back | root rot `[-PI/2, 0, PI/2]` (head toward -x), root z = 0.5 x stud x scale above the surface |
| look up / down | `neck: [-0.3, 0, 0]` / `[0.25, 0, 0]` |
| turn head | `neck: [0, 0, 0.5]` (toward the character's left) |
| lean forward / back | `hips: [0.2, 0, 0]` / `[-0.2, 0, 0]` |
| jump (surprise) | root z +0.15 m over 3 frames up, 4 frames down, arms out, `EXPR.surprised` |

Walk: legs swing `+-amp` around x, arms `-+0.8*amp` in opposition, every `step` frames (4 = hurry, 5 = walk,
6 = stroll). `headingTo(dx, dy)` gives the root z rotation that faces a direction (0 = toward the camera).

## Effects

- **Phase** (`setPhase` via `.phase()`): rim-lit blue see-through body. It stops writing depth at 0.3 and stops casting
  shadows at 0.5, so it can pass through furniture without z-fighting. A flicker = keys every 6 frames between 0.7 and 1.
- **Ripples** (`createRipples`): a glowing ring where a body crosses a surface: `RIP.add(frame, [x, y, z], rot, size)`,
  on the frame the body touches the surface; rotate `[PI, 0, 0]` for a ceiling seen from below.
- **Prop motion**: any mesh from `box()` can be keyed with `track` (the alarm clock wobble is `+-0.18` rad every
  2 frames).

## Rhythm and camera for the town-rule format

Worked demo: `assets/starter/town.js` (12 s: aerial, rule poster, whip pan, tracking run, crowd turn, close-up, cheer,
end card). Open it in the player with `?scene=town.js`.

**One clause, one shot.** The picture changes every 1-2 seconds, on the narration's clause boundaries (the same places
the 2-3 word captions break). Every montage item gets its own literal shot, even when it is only 1 s long. Long holds
(3-5 s) only for the twist and the last line.

| beat | shots |
|---|---|
| the rule (first line) | **establishing aerial** of the whole place, craning down into the street (1 shot, 2-3 s); or the rule poster first, then the aerial |
| the world (montage) | one **literal vignette** per item: medium or wide, the character doing the odd thing, a slow push-in or a short track; a top-down for anything about scale or crowds |
| the why | the **rule made visible**: a numbered poster on a wall (`CT.sign()` on `panel()`), or a marker that stays on screen for the whole film (a glowing ring under the feet, a number floating over a head) |
| me | front medium of the narrator walking toward the camera, the camera tracking backward; a close-up for the nickname |
| signs | inserts and close-ups: the odd detail, eyes, a hand; a night shot when the line says "at night" |
| the trouble | **crowd reactions** (`createCrowd` + `react('look')`, `react('jump')`); the person in charge in **low angle**; quick cuts |
| the twist | **reveal move**: extreme close-up, then a pull-back that shows the scale; or a slow push-in on the narrator's face, then a cut to what they see |
| after + button | wide of the changed place; the callback item; end on the narrator's close-up or a wide with an end card |

Camera language that sells it:

- **The camera always moves a little**: push-in, pull-out, track, slow orbit, crane. A dead-still shot reads as a
  slideshow; keep still shots for comic timing (a beat before a punchline).
- **Low angle for power** (a mayor, a monster, a bully), **high angle or top-down for the small and the many**.
- **Eye level and close for feelings**; characters often look straight into the lens on emotional lines.
- **Whip pan between places or times** (`whipOut` on the shot that ends, `whipIn` on the next, `E.setBlur` with 16
  samples on those frames); plain cuts inside one place.
- **Match the cut to the word**: the shot changes on the first syllable of the clause it shows, not after it.
- **Crowds make the town**: 15-30 extras (`createCrowd`, small shared textures) in every outdoor wide; clear their
  spots off running paths and camera paths (`clearPath`).
- **Night**: change `scene.background`, drop the hemisphere and sun, turn on emissive windows and lamps, add a moon
  (an emissive sphere or a `panel`). Do it inside `setFrame` for the shots that need it.
- **End card**: `E.overlay()` draws 2D on top of the picture in both the preview and the MP4 (`CT.subscribeButton()`,
  a title, a "part 2" card); it is drawn after motion blur, so text stays sharp.

## Camera

Keys are `[px, py, pz, tx, ty, tz]` (position, look-at target), lens 36 mm on the vertical side (vertical FOV 53 deg).
`cameraCuts(E, [{ from, keys, roll?, whipOut?, whipIn?, whipDir? }, ...])` switches shots with hard cuts at each `from`;
`whipOut: 4` / `whipIn: 5` turn a cut into a whip pan, `cam.whipping(f)` tells which frames are whipping.

| move | how |
|---|---|
| tilt down following a fall | keep x, lower both z values with the body (Max S01: target z 3.2 -> 1.0) |
| dolly in | move the position toward the target over the shot, 10-25% closer |
| low-angle hero | camera z 0.3-0.5, target at the chest, slight push |
| over the shoulder | position behind one character's head, target the other's face |
| slow orbit | position on a circle around the target, 10-20 degrees over the shot |
| shake (panic, impact) | add small noise to the position for 6-10 frames |

Keep the subject in the middle 60% of the frame (the Shorts UI covers the bottom ~20% and the right edge). Hold the
last 0.5-0.7 s of the film still.

## Checks before export

- `?f=N` opens the page at frame N; arrow keys step one frame; Space plays (no motion blur in the preview).
- Save stills with `await mp.saveStill(i)` (writes `frames/f_NNNN.png` under index i) and look at them: first, middle,
  last frame of every shot, every contact, every expression change.
- Feet on the floor (root z = floor height), hands not inside tables, heads not through ceilings, nobody standing on
  the cut-away edge.
