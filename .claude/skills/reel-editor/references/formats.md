# Reel formats that worked

Each entry: when to use it, a timeline that was approved, and what got rejected on the way.

## 1. Tutorial with voiceover (approved: GridSketch reel 46, 40 s)

Use when the user sends a voiceover script audio for a how-to.
- 0–3 s: their own desk/notebook clip, slow zoom-in, caption of the hook line ("Agar aap ARTIST ho…").
- Problem line over real footage of the pain (e.g. ruling grid lines), slightly desaturated, clock ticks.
- Title moment ("THE DOODLE METHOD!") on a riser + boom, zoom punch, small app-result card in a corner.
- STEP 1 / 2 / 3 yellow pills top-centre. Steps on the app → hand-held phone (`phone.py`) with their screen
  recording mapped section by section to the words (`APPMAP = [(t0, t1, src0, src1), ...]`), shutter flash on
  "photo".
- Payoff: their real result/drawing footage, app card PIP.
- End card.
Captions: 2–6 words, Outfit ExtraBold 80–84 px, white with a dark stroke, key words yellow, emoji at the end,
pop-in 0.12 s, at y≈330 over a top shade.
Rejected: generated sketches and circle animations (reel 44), TTS voices (Kokoro, edge-tts), black letterbox.

## 2. Process + reveal, no voice (GridSketch reel 52, 30 s)

Use when the user hands over a folder of their own drawing clips + screen recording + photos.
- Hook 0–2.4 s: the finished piece, slow zoom, "Ye DOCTOR DOOM 😳 / sirf RANDOM DOODLE se bana! 🤯".
- Materials beat (opening the charcoal), 1 s.
- STEP 1 doodling at ~5x; STEP 2 phone composite of the app steps; overlay result full screen; STEP 3 drawing
  clips at 3–4x showing the guide marks under the strokes, the phone beside the paper; finishing touches.
- Reveal: reference slides in on top, their drawing below, yellow divider, "REFERENCE vs MERA 🔥", music dip +
  riser into a boom and bell.
- End card. Music = their track at about −19 dB RMS; whooshes on every cut.

## 3. Meme + app banner (approved: reels 39 and 51, 7–10 s)

Use when the reference is a meme template.
- Keep the clip, header and audio exactly. Remove a creator watermark only if asked.
- Add the white `kit.banner()` under the clip (icon, name, tagline, "Check bio 👆").
- Caption swap only if asked — e.g. "Me when someone says [icon] GridSketch / art app is waste of time":
  erase the old line with `cv2.inpaint` on a static background, redraw in Baskerville Bold Italic (red, white
  stroke) + Baskerville SemiBold (yellow). Include the word that says what the app is ("art app").
- If it feels zoomed: meme as a rounded card at 84 % width over a dark blurred copy, banner aligned under it.
Rejected: twist scenes, end cards, extra caption lines, script fonts that are hard to read.

## 4. Overlay tracked to the footage (approved: reel 42)

Use when a logo/text should sit "on" a moving notebook or wall: track the camera with ECC
(`cv2.findTransformECC`, MOTION_AFFINE) frame to frame on a sharp plate, accumulate the transform, warp the
overlay with it. Keep it small (about 2/3 of the first guess) so it looks printed on the page.

## 5. Loop bait (~3 s)

A single striking shot + the reference hook text + a small brand tag, a 0.3 s crossfade back to frame 1 so it
loops. No end card (it breaks the loop).

## 6. Talking head / tips (from the before/after and framing reels)

Use when the user films themselves speaking (tips, story, app pitch).
- Framing: eyes at y≈670; headline box above the head for the hook or a logo; captions under the chin (y≈1090);
  b-roll box over the torso for the phone composite / drawing cut-ins.
- Two-tier keyword captions on every phrase (`fx.keyword_caption`), jump-zoom 1.0↔1.3 on sentence starts.
- One visual per noun: feature → phone card; number → counter; steps → chips; emotion → sticker.
- Brand grade on the camera footage, short accent transitions, pop on each keyword, whoosh on each cut.
- End: `Comment "KEYWORD"` CTA or the end card.

## 7. List / save-bait reel ("3 galtiyan", "5 grid tips")

- Hook = the promise ("3 galtiyan jo har beginner artist karta hai"), numbered chips 1–3 popping in.
- Progress dashes at the top fill as each item starts (`fx.progress_dashes`).
- ~2–3 s per item: item title (text animation + paired sound) + the clip that shows it; mistakes get `womp`, fixes get
  `level_up`.
- Optional dense final slide (all items on one screen, ~1 s) — people pause or save to read it.
- `Comment "TIPS"` CTA.

## 8. "After box" style — black / white / red designed edit (from reference v02; GridSketch reel 58)

Use when the user wants a heavily designed, high-energy edit of the same footage (or says "like the after box").
Every phrase gets its own designed moment, using fx.py's v02 toolkit:
- **Giant red word behind the subject** (`giant` + a cut-out on top, or `behind` with a mask): DOOM, READY, GRID…
  For drawings, a hand-traced paper polygon cut-out (`cutout_sticker`) beats automatic `paper_mask` when the
  paper fills the frame or touches the desk edges.
- **Paper collage** on off-white paper: the drawing as a white-bordered sticker, a big red condensed word, a
  blurred black serif word, and handwritten notes with curved arrows (`hand_note`, Noteworthy font).
- **Tilted mixed-type captions** (`tilted`: white Poppins Black + red Playfair italic) instead of the two-tier style.
- **Arc text** over and under an object (`arc_text`) + a **red ring swoosh** (`ring_swoosh`).
- **Shards** assembling an image (`shards`), **clones** of a card side by side (`clones`).
- **UI search bar typing + cursor click** for "open the app" (`search_bar`, `cursor`).
- **Tilted card stack** of app screens on a dark diamond-grid background (`card_stack`, `diamond_bg`) with the
  live screen recording on top and a giant red word peeking above.
- **Glowing logo reveal** on black (`logo_reveal`) for the title and the download end card.
- Transitions: `whip` (motion-blur) on most cuts, `zoom_blur` on section changes, white/invert flashes.
- Grade camera footage dark red: `grade(a, RED2, .2, 1.12, .45)`. Small red STEP tag top-left.
- Sound: `whipcut` on whips, `deep_whoosh` on zoom blurs, `capture`+`fracture` on shards, `typing`+`click` on the
  search bar, `slide_whistle` on arc text, `fail` on the problem beat.

## Lessons that apply to every format

- When a reference is given, copy its structure, timing, effects and music — but use the user's footage and
  app, not the reference's footage (unless it's a meme template).
- Each revision changes only what the feedback names; keep everything else identical.
- Screen recordings: map reel time → recording time per section; speed up long waits; never land in an
  excluded (private) range.
- `✏️` with the FE0F selector crashes the text shaper — write `✏`.
- Phone clips from WhatsApp are 1280x720 with rotation −90; ffmpeg auto-rotates when extracting frames.
