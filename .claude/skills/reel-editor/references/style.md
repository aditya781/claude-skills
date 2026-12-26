# Editing style — what makes the "after" version

From 7 before/after editing reels, framing guides and the "12 best fonts" reel. Functions are in `fx.py` / `kit.py`.

## Pacing (the biggest difference between raw and edited)
- **Something changes on screen every 0.5–1.5 s** — a caption word, a card, a sticker, a zoom — even in a single
  take with no cuts. A bigger layout change (cut, cut-in, new scene) every ~1.5–4 s.
- Each spoken idea gets its own visual: **one visual per noun** (feature name → phone/app card; "3 steps" → three
  chips; "1200 drawings" → counter). Cards stagger in 0.4–0.5 s apart on their word (`glass_card` + `slide_up`).

## Captions
- **Two-tier keyword caption** (dominant pattern): small helper words appear one by one, ONE big keyword per phrase
  pops in with glow — `fx.keyword_caption(helper, keyword, t, below, color)`. Keyword fonts: Anton/Bebas (condensed caps)
  or Montserrat/Poppins Black (heavy lowercase). Helper: Poppins/Inter ~46 px, or Playfair/Instrument Serif italic for
  a classy mix. Pick keywords = nouns, numbers, emotion words, one per 2–5 words. Accent colours: yellow (default),
  cyan, lime, magenta, lavender; **red for negative words** (galti, waste, tedha).
- Keyword entrance: scale 1.25→1.0 + blur→sharp over 0.2 s (`fx.pop_in`). Keep the phrase until the next one; clear instantly.
- **One word at a time** (`fx.word_caption`) for fast talking stretches; uppercase, yellow keywords.
- The existing chunked caption (`kit.caption`, Outfit ExtraBold 80 px, white + dark stroke, yellow keywords, at
  y≈330 over footage) is still right for silent footage reels like reel 52.
- **Icon/emoji under the keyword** when it names a thing (app, phone, pencil): pop ~0.15 s after the keyword.
- **Highlighter box** behind a sub-line for emphasis (`fx.highlighter`).
- **Text animations** for single power words or titles (`fx.animate`): typewriter, random_typewriter, random_rise,
  stretch_in, squeeze, flicker, vhs, font_change, terminal, pop, slam — always with the paired sound (`Mix.anim`).

## Fonts (bundled in assets/fonts; `kit.font(family, size)`)
| Use | Fonts |
|---|---|
| Hooks / titles | Clash Display (`clash`, `clash-bold`), Archivo / Archivo Black, Anton, Bebas Neue |
| Captions | Gabarito, Inter, Instrument Sans, Poppins, Outfit (brand) |
| Educational / list | Montserrat, Poppins, Playfair Display (headings) |
| Elegant / meme captions | Playfair italic, Instrument Serif italic, Baskerville (system, approved in reel 51) |
| Never | Papyrus, Arial, Comic Sans |
Two families per reel at most (one heavy display + one clean caption font). The brand end card stays in Outfit.

## Zoom & framing
- Base crop ~1.2–1.4× tighter than the raw clip. For a face: eyes at y≈670 (35 %), never at 22 % (too close; leaves
  no room for the headline). For hands/paper: keep the action in the middle third.
- Alternate framing between 1.0× and ~1.3× on sentence starts / key words — hard jump-zooms are fine; or a quick
  punch (`kit.punch`). Not more than once per ~1.5 s.
- **Letterbox open** hook (`transition('letterbox_open', im, t/0.5)`) and **focus brackets** around a face/object
  (`fx.focus_brackets`) for "look here" moments.

## Transitions — short accents only (2–6 frames, centred on the cut)
pixel_blocks (accent colour squares), light_sweep (white diagonal streak), flash, gradient_flash (pink→orange, between
sections), invert (1–2 frames on a punchline), light_leak (on a "but…" turn). One accent per cut at most; plain hard
cuts are fine in between. No 1 s dip-to-black in reels under 20 s.

## Overlays
- Glass UI cards (frosted, rounded r≈28, white 15 % fill, thin border, soft shadow) for features, stats, steps.
- Count-up numbers (`fx.counter`) for stats — only real numbers.
- Pill labels with dashed arrows (`fx.label_arrow`) pointing at parts of a drawing ("Eyes yahan", "Proportion sahi ✅").
- Emoji stickers near emotion words, popping in and gently floating (`fx.sticker`).
- List progress dashes at the top (`fx.progress_dashes`) for "3 steps" / "5 tips" reels — a cheap retention device.

## Grade (camera footage only — never the app screen recording)
`fx.grade(arr, tint, strength)`: brand-colour split tone in the shadows (+ contrast, soft vignette). Keep it subtle
(strength 0.15–0.25) on drawings so the paper still looks white-ish. `fx.bw()` for a fast b-roll montage.

## Layout (1080x1920, see kit.LAYOUT)
Safe rectangle x 150–930, y 220–1500 (captions may go to 1600); avoid x>930 below y 900 (button column).
Talking head template: headline box (285–790, 225–515) above the head · eyes at y≈670 · captions centred y≈1090 ·
b-roll box (285–790, 1160–1480) over the torso. Check previews with `kit.safe_overlay(frame)`.

## Things from the references that don't fit this user
The before/after "portfolio" wrapper, keying the creator over other people's viral reels, glowing-brain / orbiting
logo assets, 3D carousels, paper-collage face cut-ups (unless asked), and grading app UI.
