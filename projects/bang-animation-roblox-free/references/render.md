# Preview, render, review

## Project layout

```
<project>/
  narration.txt  shots.json  captions.json  sound.json
  audio/      narration.mp3  words.json  soundtrack.wav  stems/
  three/      (copy of assets/starter)  scene.js  lineup.js  sNN.js  frames/
  render/     film.mp4  film.json  film.ass
```

One scene file can hold the whole film (one `setFrame` that picks the shot by frame), or one file per set
(`s01.js`, `s02.js`) when shots use different sets; exported frames keep their global frame numbers either way.

## The HTML preview (step 6, before any MP4)

```
python three/serve.py 8800
```
`http://localhost:8800/` opens the player (`three/player.html`; add `?t=12.5` to open it at a second, handy when the user
reports a fix). It renders the scene live in the browser, clocked by
`audio/soundtrack.wav`, so picture and sound stay in sync while seeking. It reads, all optional:

| file | gives |
|---|---|
| `audio/soundtrack.wav` | the clock and the sound (no file: a silent clock) |
| `shots.json` | title and chapters: `chapters: [{"f": 1, "title": "Alarm rings"}, ...]`, or one chapter per shot (`id`, `f0`, `vo`) |
| `captions.json` | subtitles, the same words and styling the MP4 burns in |

Player controls: big play button, play/pause, previous/next chapter, seek bar split into chapter segments (hover shows
time, frame and chapter; drag to scrub), volume slider and mute, time, current chapter, CC (subtitles on/off), settings
(speed 0.5-2x, quality Full or Half, loop), fullscreen, a chapter list beside the video (click to jump). Keys: Space
play/pause, arrows one frame, Shift+arrows one second, `[` `]` chapters, M mute, C subtitles, F fullscreen.
Volume, mute, subtitles and quality are remembered.

What to tell the user when sending the preview: the link, that it plays live in their browser (Chrome or Edge), that
it has no motion blur yet, and how to ask for changes ("chapter 3 at 0:12, Mom should turn faster"). If the GPU is slow
the side panel says so; Settings > Quality > Half makes playback smooth.

Serving: `serve.py` binds to 127.0.0.1, serves the project folder (so `../audio` is reachable) and answers byte-range
requests, which browsers need to seek inside the audio. A plain `python -m http.server` breaks seeking.

`http://localhost:8800/three/?f=45` opens the scene page alone (editing): arrows step frames, `mp.saveStill(i)` saves
the canvas, `mp.portrait(...)` in scenes that define it.

## The MP4 (step 7, after the OK)

```
python <skill>/assets/scripts/render.py <project>/three [--frames all|1-123] [--gpu auto|on|off] [--encoder auto|cpu|nvenc|qsv|amf|videotoolbox]
```

1. Starts its own server and a **headless Chrome or Edge** (found automatically; `--browser PATH` to choose).
2. **GPU first**: WebGL on the graphics card (Direct3D 11 on Windows). The page reports its renderer; if WebGL cannot
   start on the GPU (no GPU, broken driver, remote session) the render restarts with **SwiftShader on the CPU**.
   With `--cpu-blur 1` (default) the CPU path renders 1 motion-blur sample instead of 5 to stay usable.
3. Every frame is rendered with motion blur and saved to `three/frames/f_NNNN.png` (the folder is cleared first).
4. **One ffmpeg pass**: frames + `audio/soundtrack.wav` + subtitles from `captions.json` -> `render/film.mp4`, on the
   first GPU encoder that works (NVIDIA NVENC, Intel Quick Sync, AMD AMF, Apple VideoToolbox), else libx264 on the CPU.
   If the GPU encoder fails mid-way, it encodes again with libx264.
5. Writes `render/film.json`: renderer, GPU or CPU, ms per frame, encoder, timings. Tell the user what was used.

Measured on one PC (S01, 123 frames, 1080x1920):

| path | frames | encode |
|---|---|---|
| GPU (RTX 3070 Ti, D3D11) + NVENC | ~0.13 s a frame (16 s with start-up) | 2 s |
| CPU (SwiftShader), 5 blur samples | ~7 s a frame | libx264, 1 s for 10 frames |

A 38 s Short (1140 frames) is about 2.5 minutes on that GPU; on the CPU fallback with 1 blur sample expect roughly
half an hour, so say so before starting it.

Manual pieces, when needed: `encode.py` (frames -> MP4, `--compare a.mp4 b.mp4` side by side), `captions.py` (burn
captions into an existing video), `encoders.py` (lists the encoders that work on this machine).

## Captions (`captions.json`)

```json
{ "words": "audio/words.json", "script": "narration.txt", "keys": ["PHASE", "BASEMENT", "HUG", "HOMEWORK"],
  "y": 1240, "size": 160, "chunk": 3, "safe": 0.15, "font": "Bangers",
  "extra": [{ "words": "audio/words_signoff.json", "t": 35.35, "y": 330, "keys": ["SUBSCRIBE"] }] }
```
`safe`: a margin of 15% of the width on the left and on the right (default), so captions stay inside the middle 70%:
a caption wider than that is split into two balanced lines, and shrunk only if a line is still too wide. The preview
(`lib/captions.js`) and the burn-in (`scripts/captions.py`, measured with the real font through Pillow) use the same
rule. `chunk`: up to N words shown together (1 = one word at a time). Use 3 for fast narration (the town-rule format,
~2.8 words a second), where single words would flash; a chunk also ends at punctuation and at pauses, and keywords
are coloured one by one inside it. One event per chunk, capitals, size 160 on the 1080x1920 frame (a long word fills about a quarter of the width; the
older 220 felt too big), white with a black outline that scales with the size (9 px at 160) and a soft shadow,
keywords yellow, pop 72% -> 112% ->
100% over 140 ms. The script's spelling replaces the recogniser's when the word counts match. Bangers ships with the
project (`three/lib/fonts/`, SIL OFL 1.1, licence in `fonts/license/`): the player loads it with `@font-face` and
ffmpeg burns the same file, so every browser (Chrome, Edge, Firefox) and the MP4 match with nothing installed. Move `y` for shots where a face
sits at the caption height.

## Review before delivery

- Watch the MP4 end to end: every cut on a word, every effect on its action, no caption over a face, the last frame held.
- Loudness: `ffmpeg -i render/film.mp4 -af ebur128=peak=true -f null -` reads about -14 LUFS.
- Tell the user what is synthesized (effects, textures) and what nobody has listened to.

## Troubleshooting

| problem | fix |
|---|---|
| player: seeking jumps back to 0:00 | the server does not answer byte ranges: use `three/serve.py`, not `python -m http.server` |
| black page, a module failed | open through the server (not file://); check the importmap paths |
| page never renders | an image path in a texture slot does not load; check the console for 404 |
| render.py: "no Chrome, Edge or Chromium found" | install one, or pass `--browser` |
| render.py fell back to the CPU on a PC with a GPU | update the graphics driver; remote desktop sessions often have no GPU; try `--gpu on` to see the error |
| render.py stalls at a frame | render.py resumes from the next frame by itself (up to 3 times); if it still stops, rerun with `--frames N-` from that frame and `--keep-frames` |
| a long export stops around frame 250 | frames must be posted as ArrayBuffers (as `engine.js` does), not Blobs: Chrome's blob store fills up |
| textures look washed out | a canvas texture missing sRGB: use `engine.texture()`, not `new CanvasTexture` |
| two characters change face together | a shared face texture: `buildAvatar` makes a unique one; do not reuse `P.faceTex` |
| shadow acne / stripes on walls | raise `sun.shadow.normalBias` a little (0.02 -> 0.04) |
| ripples invisible | the ring faces the wrong way: rotate `[PI, 0, 0]` for surfaces seen from below |
