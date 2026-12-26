# Sound design

From the SFX / music guide reels ("viral sounds", "Sound effects 101", text-animation ↔ SFX pairs, background
music per video type). Core idea they all repeat: **even simple SFX on every cut and pop lifts perceived quality,
and the sound's texture must match the motion** ("stop pairing your text animations with random sound effects").

**Use the real sounds cut from the reference reels** (`assets/sfx/`, catalogue in `assets/sfx/README.md`). The
user has the rights to them. Synthesized versions (`synth_<name>`) are only a fallback.

## Event → sound
| Event | Sound (`Mix.lib` key) | Timing / level |
|---|---|---|
| Hook / first frame, grab attention | `viral/faah` (loud, comedic) or `motion/vault` / `boom` + `pop` on the keyword | frame 0; loudest SFX (−18 dB) |
| Hard cut / scene change | `whoosh` (= transition/woosh_1), `whoosh2`, `motion/whipcut` | peak ON the cut → `Mix.cuts()` starts it 0.22 s early; −26 dB |
| Slow / cinematic transition | `deep_whoosh`, `film_burn`, `cinematic/remembering_woosh`, `reverse` | start ~0.3 s before the cut |
| Caption / card / sticker appears | `pop` (cartoon/pop), `click`, `toggle` | the frame it scales in; quiet (−30…−34 dB) |
| Text animation | `Mix.anim(kind, t)` → the exact paired sound from the reels (textanim/*) | same start frame, cut to the motion length |
| Zoom punch / "this matters" statement | `viral/core`, `hit` | zoom start frame |
| Comedic punchline / ironic beat | `vine_boom`, `bruh`, `huh`, `bonk`, `oof`, `womp` | right after the line |
| Suspense before a reveal | `riser` (viral), `metallic_rise`, `ascent`, `pressure`, `heartbeat` → silence → `boom` | `Mix.reveal(t)` |
| Reveal something unexpected | `reveal_sting` (viral/among_us_reveal), `boom` + bell | on the reveal frame |
| Success / result / tick mark | `level_up`, `level_complete`, `coin`, `power_up` | on the frame it lands |
| Mistake / fail | `womp` (cartoon/womp_womp), `cinematic/downer`, `fracture`, `oof`, `gaming/health_low_beeps` | on the mistake frame |
| Photo taken / freeze frame / before-after | `shutter` (transition/camera_shutter), `capture` | the flash frame |
| App tap / toggle / notification | `click`, `toggle`, `notification` | finger contact |
| Count-up number / loading | `counter` (ui/glitchy_counter), `loading`, `datastream` | during the count |
| Glitch accent | `glitch` (ui/glitch) | follows the glitch frames |
| Drawing / doodling footage | `Mix.scratch(a, b)` (pencil scratch, synthesized) or `action/brushing` | continuous under the shot, −31 dB |

Meme sounds are strong flavour: one or two per reel at most, on real jokes only.


## Music
- **Default bed:** `assets/music/doodle-ref-r2-bed.mp3` (music stem of the "How to make sketching on grids"
  reference, used under reels 43–46 and 54; start at 3.0 s). Alternatives: `doodle-ref-r1-bed.mp3`, `doodle-ref-r3-bed.mp3`.
  **Never use `~/Downloads/background.mp3`** — the user said they don't like it.
- **By reel type** (from the music-guide reels): tutorial/educational → steady beat, low or no vocals; emotional /
  transformation story → mellow piano/indie; process timelapse → groovy/lofi; positive reveal → upbeat indie-pop/synth.
- **Songs:** the user has said they may use everything from their reference reels. `assets/sfx/music_previews/` holds
  2.8 s previews of the trending tracks from the references — too short for a music bed, but good for choosing. Use a
  full track when the user supplies the file (never `~/Downloads/background.mp3` — the user dislikes it) or a stem pulled from a reference reel
  (`music.py`). Otherwise name 2–3 songs to add in Instagram's music picker (start them at the hook, not 0:00) and
  render with the user's track or none.
- **Levels:** no voice → music around −19 dB RMS in the mix. With a voice → `duck=True` (−29 dB under speech,
  −22 dB in gaps). `render.py` normalises the final mix to about −14 LUFS (what the reference reels measure).
- **Energy map:** hook = music starts immediately (0.3 s fade at most), body steady, reveal = riser → silence beat →
  hit, end card = 1 s fade.
- Cut on the beat when the track has a clear pulse; text pops on off-beats.

## Track-card / sound-list reels
If the user wants a "sounds you should use" style reel: one full-screen card per item (~2.5–3 s each) with the name,
a waveform or album-art tile, the sound playing un-talked-over, and a `Comment "SFX"` CTA.
