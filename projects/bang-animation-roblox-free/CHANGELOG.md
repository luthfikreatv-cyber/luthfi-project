# Changelog

## 2.0.0-free — 2026-12-24 (rombakan Muse)

Fork/rombakan dari bangtutorial/bang-animation-roblox (MIT) untuk Muse sebagai eksekutor dan
model Gemini free tier saja: script `gemini-3.8-flash`, TTS `gemini-3.8-flash-tts`, transkripsi
`gemini-transcribe-1` (lihat `models.free.json`, `EXECUTOR.md`, `assets/scripts/gemini_free.py`).
Konektor berbayar (ElevenLabs/Higgsfield), model gambar, dan model musik dikeluarkan dari alur.
Entri di bawah ini adalah changelog upstream.

## 1.7.1 — 2026-12-22

**Two-line captions sit close together in the MP4, as in the preview.** The burned-in line break used the font's full
box height (160 px at size 160) and left a wide gap; `captions.py` now places each row itself, one em apart (91 px).

## 1.7.0 — 2026-12-19

**Creatures are not blocks.** New `lib/creature.js` sculpts monsters, giants, animals and other non-human characters
from parts: a skull with a muzzle and a nose, a hinged lower jaw that opens onto a mouth cavity (tongue, small teeth,
fangs or a jagged row), cheeks, 1-3 eyes set into the skull (iris and pupil as caps on the eyeball, round or slit,
optional glow) with furry lids and brow ridges, horns, ears, a crest, spikes, a tail, round or clawed hands. Fur is
real geometry (shells grown along the surface) or smooth skin. 8 expressions move the parts; face, palm and eye
points help the cameras. The rule is in SKILL.md and
`references/characters.md`: only the townspeople are blocky avatars, everything else is designed per story.
The street car is now a rounded toy (smooth profile, bevelled body, sloped glass, bumpers, lamps, hubcaps).
Brighter default look: AgX exposure 0.8, saturation 1.45, contrast 1.12 (the older values read dull and grey).

## 1.6.1 — 2026-12-19

**The caption font ships with the skill.** Bangers (SIL OFL 1.1) is in `lib/fonts/`: the preview player loads it with
`@font-face` and `captions.py` points ffmpeg at the same file, so Chrome, Edge, Firefox and the MP4 show the same
captions with nothing installed (Firefox could hide installed fonts from pages and fell back to Impact).
The preview player shows a credit line under the chapters: bang-animation-roblox (GitHub) by Bang Tutorial (YouTube).

## 1.6.0 — 2026-12-19

**Toy-realism look, on by default.** New `lib/cinematic.js`: depth of field focused on the camera's aim target (strong
in close-ups, almost none in wide shots), reflections from an environment map built from the sky palette (a neutral
room indoors), normal maps computed from the tiled code textures, glossier toy-plastic avatars (tagged by
`lib/avatar.js`) and outdoor haze. No bloom and no colour grading. Every starter scene uses it; `?look=flat` compares
without it. `sky.setTime()` now returns early when the palette does not change (cheap to call every frame).

## 1.5.0 — 2026-12-19

**Skies that are never empty.** New `lib/sky.js`: a gradient dome (day, dusk, night, overcast), puffy cartoon clouds
that drift around the whole horizon, twinkling stars and a moon (or sun) with a soft glow, all in code. It follows the
camera and updates after each frame through the new `E.afterFrame` hook, so exports and motion blur match. `town.js`
and `street.js` use it; the rule is in SKILL.md and `references/sets-and-lighting.md`. The preview player no longer
shows the technical line (length, fps, frames, GPU) under the title.

## 1.4.1 — 2026-12-19

New icon (`icon.png`). The "free & offline" wording is gone from the README (badge and section),
the plugin descriptions and the social preview image.

## 1.4.0 — 2026-12-19

**Real towns.** New `lib/buildings.js`: houses and shops with gable, hip, shed or flat roofs (shingles or clay tiles),
trim, framed windows, doors, steps, porches, chimneys with animated smoke, awnings, signs and snow; street props
(round, pine and bare trees, bushes, picket and rail fences, mailboxes, lamps, benches, bins, hydrants, cars,
snowmen, flower pots) and `dress()` to scatter them without blocking paths or camera lines. New code textures:
`siding`, `shingles`, `roofTiles`. New `street.js` catalogue (`?snow=1`). The `town.js` demo is rebuilt with it.
Rules: the place comes from the story, houses get real roofs, and no street is empty. The preview player opens at
a given second with `?t=`.

## 1.3.1 — 2026-12-19

**Music is the user's choice.** The skill no longer makes background music. The user brings a track (or none);
the mixer takes `from`, `loop`, `fade_in` and `fade_out`, and the guide keeps the bed 10-14 dB under the narration.

## 1.3.0 — 2026-12-19

**Characters designed per story.** Hair is built from parts (fringe, top, back, sides, ties, volume, length) instead
of fixed presets; face sheets take options (eye shape and size, brows, lashes, freckles, blush, glasses, moustache,
wrinkles); extras get random hairdos and six face recipes. Rule: no two main characters share a look, and nothing is
copied from the worked example.

## 1.2.1 — 2026-12-19

No badge on every hoodie and no plaid on every shirt (both are options now). Captions keep a 15% safe area on each
side and wrap or shrink to fit. Player bar icons keep a fixed width between chapters.

## 1.2.0 — 2026-12-19

**The town-rule format.** Script structure for "In this town, ..." stories (nine beats, timing, original premise
seeds, a worked example), shot rhythm and camera language, kid voice by pitch shift (`"pitch": 4`, same length),
2-3 word caption chunks, a crowd module (`crowd.js`), rule posters and an end-card overlay drawn in code, whip pans,
and the `town.js` demo. Render fix: frames are posted as ArrayBuffers and the render resumes after a crash.

## 1.1.0 — 2026-12-19

**Preview first, MP4 second.** HTML preview player (chapters on the seek bar, play/pause, volume, subtitles on/off,
speed, quality, fullscreen, keyboard keys). `render.py`: headless Chrome or Edge on the GPU with a CPU fallback, GPU
video encoders with a libx264 fallback, subtitles and soundtrack in one command. Preview captions match the burned-in
size; default caption size 160.

## 1.0.0 — 2026-12-19

First release: blocky avatars, sets, lights and animation in three.js (ported from a Blender project), clothing,
faces and set textures drawn in Canvas2D, cartoon sound effects synthesized in numpy, captions burned with ffmpeg.
Worked example: "Max Phase Through", shot S01.
