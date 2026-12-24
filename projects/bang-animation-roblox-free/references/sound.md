# Sound: narration, effects, music, master

## Narration (Muse makes it, free tier)

Muse writes the voice-over script (`script.md`, step 3) and generates the narration with a Gemini free-tier
TTS model: `python assets/scripts/gemini_free.py tts --text-file narration.txt --out audio/narration.wav`
(model and fallbacks in `models.free.json`). A sign-off line can be a second file placed later (`"t": 35.35`).
If the free quota runs out, use the next free fallback model or the user's own recording; never switch to a
paid TTS or connector without the user's explicit OK.

### The kid voice: pitch the narration up

The narrator of these shorts sounds like a kid. The reliable way: generate a bright young-adult voice, and
the mix raises its pitch without changing its length, so word timings, frames and captions stay valid:

```json
"vo": [{"file": "audio/narration.mp3", "t": 0, "pitch": 4}]
```

- **+3 to +5 semitones** is the range (a rough guide, not checked by ear: +3 older kid, +5 younger). Above about +6 it
  turns into a chipmunk; below +2 it barely changes. Start at +4 and let the user judge it in the preview.
- The formants move with the pitch on purpose (that is what makes it sound like a smaller person). If a voice already
  sounds young, use +2 or nothing.
- `soundtrack.py` uses ffmpeg's `rubberband` filter when ffmpeg has it (better quality), otherwise
  `asetrate + atempo` (works in every ffmpeg). Measured on a 33.8 s file at +4: rubberband kept 33.80 s and moved the
  median pitch 246 -> 312 Hz; the fallback kept 33.78 s, 246 -> 306 Hz.
- Run the word timings on the original file; the pitched one has the same timing.
- A second voice (a character line recorded separately) can take a different pitch: a gruff mayor at -2, a tiny
  sibling at +6.

## Sound effects (free, `scripts/sfx.py`)

All effects are computed in numpy: no recordings, no downloads, no licences to track. They read as cartoon effects.
Checked with earshot (a local audio model that matches a sound to a description; z >= 3 = strong); nobody has listened
to them yet, so say so when you deliver.

| sound | use | check |
|---|---|---|
| `alarm(seconds)` | alarm clock ringing | strong (z 3.1) |
| `slide_whistle(seconds, f0, f1)` | falling, sinking (f0 > f1) or rising | strong (z 5.8) |
| `boing(seconds, f0)` | jumps, surprise, bounces; climb f0 for a group (196, 247, 294 Hz) | strong (z 3.7) |
| `bloop(f0)` | passing through a surface, ripples; step f0 down for a sequence (440, 350, 294) | strong (z 3.1) |
| `shimmer(seconds, root)` | a power switching on, magic | strong (z 3.8) |
| `whoosh(seconds)` | fast moves, swings, whip pans; align on its peak | strong (z 4.0) |
| `pop(f0)` | things appearing, buttons, subscribe pop | strong (z 4.3) |
| `knock(f0)` | wood: a door tap, a box, steps on wood (f0 180-300, quiet) | reads as "wooden block hit" (z 4.7) |
| `thud(heavy)` | body landing | reads as a punchy impact / kick (z 2.4 as "thud") |
| `click()` | button press | weak (z 2.0) |
| `ding(f0)` | notification bell, the happy ending | plausible (z 2.8) |
| `rattle()`, `clatter()` | metal rattle, spoon falling | not recognised (z 0.7, 1.4): use quietly or skip |

Audition: `python sfx.py --demo out/` writes one WAV per sound. If the earshot skill is installed, check a new or
changed sound with `earshot match out/boing.wav "a cartoon spring boing"` before using it.

### Where effects go (Max project density: ~1 effect per second)

Every effect is caused by something on screen: an alarm ringing, a landing, a power switching on, a pass through a
surface, a jump, a spoon dropping, a button. Nothing on camera moves, cuts or captions. Footsteps only when a character
visibly walks and is solid. A big landing is the loudest effect (-8 dB peak); ordinary hits -15 to -20; small details
-24 to -32.

## Sound rhythm for the town-rule format

- **The narration carries it**: it runs almost wall to wall; music and effects sit under it and never mask a word.
- **A light effect on each montage item** (a pop, a bloop, a boing, a knock) on its first frame: the list becomes a
  rhythm. Vary them; never the same sound three times in a row.
- **A whoosh on every whip pan**, peak on the cut (`"align": "peak"`).
- **Silence before the twist**: pull the music down (or out) for 0.5-1 s before the twist line, then one hit or a
  shimmer on the reveal word.
- **Crowd moments**: a group of boings for a crowd jump (climbing pitches), a soft pop per head that turns is too much:
  one whoosh for the whole turn.
- **The button**: a ding or a pop on the end card.
- **Music by tone** (optional): warm twist = light piano or pizzicato that softens at the emotional beat; spooky twist
  = a low drone and a music box, the drone cut at the chill; comedy = a bouncy bass and ukulele that stops dead before
  the punchline.

## Music: the user's choice

The skill makes **no music**. The default film has narration and effects only; the user decides whether it gets a
track and which one. When the film is built, ask once: "Want background music? Send the file (or say none)." Then:

- **The user's file**: put it in `audio/`, add a `music` block to sound.json. Pick the stretch with `from` (seconds into
  the track; skip a long intro), `loop: true` if it is shorter than the film, `fade_out` 1.5-2 s. Measure the track's
  loudness first: a dense or bright track needs a lower `gain_db`.
- **Licence**: say plainly that the user is responsible for the track's rights. A track ripped from someone's video is
  fine for a private test, not for publishing: for a public video it must be the user's own, licensed, or from a free
  library (for example the YouTube Audio Library) with its terms noted in the project.
- **No generated music**: Lyria and similar music models are paid, so they are out of this free route. Use a synthesized bed or the user's file.

What tends to fit the town-rule format: a slow, dreamy, slightly sad bed (music box, soft piano, lots of reverb, little
bass) under a warm or eerie story; a bouncy one under comedy.

Place the first note on a key frame (Max: the moment he lights up), duck 5 dB under the narration, ride it down for the
warm moment (-5 to -10 dB) and fade the last 0.3 s. Under wall-to-wall narration keep the bed 10-14 dB under the voice
(measure the stems: `audio/stems/vo.wav` vs `music.wav`); a small ride up (+2 to +3 dB) from the twist to the end card
lifts the ending.

## sound.json and the mix (`scripts/soundtrack.py`)

```json
{
  "fps": 30, "duration": 38.0,
  "vo": [{"file": "audio/narration.mp3", "t": 0, "pitch": 4}, {"file": "audio/signoff.mp3", "t": 35.35, "pitch": 4}],
  "music": {"file": "audio/music.mp3", "t": 2.13, "gain_db": -15.5, "duck_db": -5,
            "ride": [[0, 0], [20.4, 0], [20.9, -5], [27.3, -10], [27.7, 0], [37.7, 0], [38.0, -30]]},
  "sfx": [
    {"f": 1,   "sound": "alarm", "args": {"seconds": 1.1}, "peak_db": -27, "pan": 0.12, "align": "start"},
    {"f": 66,  "sound": "shimmer", "args": {"seconds": 0.5}, "peak_db": -30},
    {"f": 66,  "sound": "slide_whistle", "args": {"seconds": 1.1, "f0": 900, "f1": 290}, "peak_db": -23, "align": "start"},
    {"f": 69,  "sound": "bloop", "args": {"f0": 440}, "peak_db": -16},
    {"f": 102, "sound": "thud", "peak_db": -8},
    {"f": 110, "sound": "knock", "args": {"f0": 520}, "peak_db": -21}
  ]
}
```

`python soundtrack.py sound.json --out audio/soundtrack.wav --stems audio/stems` places everything (frame numbers from
the animation keys), pans equal-power, ducks the music, and masters to -14 LUFS / -1.5 dBTP in two loudness passes.
Alignment: `onset` (default: the attack on the frame), `peak` (whooshes), `start` (long sounds), `end` (risers).
