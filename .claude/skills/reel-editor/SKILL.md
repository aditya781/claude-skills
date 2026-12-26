---
name: reel-editor
description: Edit short vertical promo reels (Instagram Reels / YouTube Shorts, 1080x1920 MP4) for an app from the user's own footage, screen recordings, photos, meme or reference reels, and voiceovers — captions, hand-held phone composites of the app, music and sound effects, end card. Use this whenever the user asks to create, make, edit, redo or tweak a reel, short, promo video or meme video, hands over a folder of clips or a reference reel ("make one like this"), sends a voiceover (e.g. ElevenLabs) to cut a reel to, or gives feedback on a previous reel ("make it shorter", "change the font", "add my logo") — even if they never say "video editing".
---

# Reel editor

Make short vertical promo reels the way this user likes them: real footage, the real app, tight captions,
clear sound, and a branded end card. Brand values (app name, icon, fonts, colours, CTA) live in
`config.yaml`; the scripts read it, so nothing below is tied to one app.

## Setup (once per machine)

```bash
bash <skill>/scripts/setup.sh            # core env in <skill>/.venv
bash <skill>/scripts/setup.sh --voice    # + faster-whisper (voiceover word timings)
bash <skill>/scripts/setup.sh --music    # + demucs (music from a reference reel)
```
Run every script with `<skill>/.venv/bin/python`. Needs ffmpeg. Work in a fresh folder per reel inside the
session scratchpad (e.g. `<scratchpad>/reel-NN/`); final files go to `output_dir` with `output_prefix` + the
next free number (look at what's already there — never overwrite an earlier reel).

## The user's rules (learned from rejected versions)

These come from real feedback; follow them unless the user says otherwise for a specific reel.

1. **Their own footage first.** Build from the clips and photos they give you. No generated or animated
   stand-ins (fake drawings, card animations, mascots) — they read as fake. Stock footage only for shots they
   can't film, and never claim stock footage was made with the app.
2. **Show the app on a real phone.** Use `phone.py` (a real hand holding a phone, their screen recording on
   it), or their own clips where the phone is visible. Never show a competitor's UI.
3. **Privacy: never show their photo gallery / picker, notification shade, or chats** from a screen recording.
   Run `privacy_scan.py`, write down the excluded time ranges (with a margin for slide animations), and check
   every source frame you use against them before rendering.
4. **Voice must be human.** Use the voice they send (their recording or ElevenLabs) as is — only tighten
   pauses. Never generate a voice with TTS; if a reel needs narration and there is none, write a script for
   them to record (Devanagari for Hindi, English words in Latin script, brand name spelled phonetically,
   e.g. "ग्रिड स्केच", so the voice says it right).
5. **Instagram safe zones.** Safe rectangle x 150–930, y 220–1500 (captions may reach 1600). Nothing important
   at x>930 below y 900 (like/comment/share column). Check previews with `kit.safe_overlay()`.
6. **Meme reels: keep the meme untouched.** Add only what was asked (usually an app banner in the empty area,
   maybe one caption swap). No twist scenes or end cards unless asked. If it looks "zoomed", shrink the meme
   into a rounded card with padding over a blurred copy of itself.
7. **Short.** Most reels 10–30 s. If they say "too long", cut whole sections, not just speed.
8. **Hook in the first second.** Open on the most surprising frame (the finished result, the punchline) with
   a 3–7 word hook on screen by 0.3 s. Pick a hook type from `references/hooks.md` and rotate types between reels.
9. **End card** (except meme and loop reels): icon, app name, one-line hook, privacy line, yellow CTA pill —
   `kit.end_card()`.
10. **Rights.** The user has said they have permission for media they hand over; don't ask about it. But don't
    go and download copyrighted shows, films or character art from the web yourself — ask them for the files.
11. **Keep it moving.** Something changes every 0.5–1.5 s (caption word, card, sticker, zoom); one visual per
    spoken idea. Details in `references/style.md`.
12. **Every motion has a matching sound.** Whoosh on cuts, pop on captions, the paired sound for each text
    animation, riser → silence → hit on reveals (`references/sound.md`). Use the real sounds cut from the
    reference reels (`assets/sfx/`). Music: the user's own track files, or name songs for Instagram's music picker.

## Workflow

1. **Look at everything.** `probe.py <folder> <work>/probe` → read the contact sheets. Note which clip shows
   what, where the good seconds are, rotation, audio. For screen recordings run `privacy_scan.py` and read its
   sheets.
2. **Pick a format** from `references/formats.md` (tutorial, process + reveal, meme banner, tracked overlay,
   loop, talking head, list, after-box designed edit) and a **hook** from `references/hooks.md`. Plan a timeline: a table of
   time → footage (clip, source start, speed) → caption/effect → sound. Cut on voice words if there is a
   voiceover (`voice.py` gives word times).
3. **Write the reel script** (`<work>/reel.py`) — copy `references/example_reel.py`. It defines `TOT` and
   `frame(i)` using `kit.py` (`Clip`, `cover`, `zoom`, `caption`, `pill`, `punch`, `font`, `end_card`),
   `fx.py` (`keyword_caption`, `animate`, `transition`, `glass_card`, `counter`, `label_arrow`, `sticker`,
   `comment_cta`, `grade`) and `PhoneComposite` for the app. Style choices: `references/style.md`.
4. **Preview before rendering.** `render.py preview <work>/reel.py 0.5 3 8 ...` → read `preview.jpg`.
   Check: captions readable and inside safe zones, nothing blurry or cut off, the right moment of each clip,
   no private frames. Fix and re-preview — it's far cheaper than a full render.
5. **Sound.** `audio.py`'s `Mix`: voice (if any), music (theirs, or `music.py` from a reference reel — ducked
   under the voice), `cuts()` on every cut, pops on caption changes, `anim()` for each text animation (same start
   time as the visual), `scratch()` under drawing shots, shutter on photo moments, `reveal()` on the payoff,
   `success()`/`fail()` on right/wrong moments. Table in `references/sound.md`.
6. **Render + verify.** `render.py render <work>/reel.py <work>/mix.wav <output>` prints video/audio lengths and
   writes `final_strip.jpg` from the final file — read it. With a voice, re-transcribe the final mix with
   faster-whisper to confirm the words are clear over the music.
7. **Report** (see below). Then wait for feedback; each revision is a new numbered file.

## Reporting to the user

Lead with the path and length. Then a short time-by-time table of what plays (footage + caption), the sound
design in one or two lines, the hook type used, Instagram music suggestions if the reel was rendered without a
trending song, what you verified (lengths match, frames checked, privacy ranges excluded), and
honest caveats: anything not real (stock hand, generated element), music you couldn't hear, a pronunciation
that sounded off. Keep it scannable; the user reads on a phone-sized attention span.

## Files

- `scripts/kit.py` — safe zones + layout, font registry, captions, pills, emoji, zoom/punch, cover-crop, end card, banner, contact sheets
- `scripts/fx.py` — keyword captions, the v02 "after box" toolkit (giant word behind subject, arc text, tilted captions, collage stickers + hand notes, shards, clones, search bar + cursor, card stack, whip/zoom blur, logo reveal), text animations (+ paired sounds), accent transitions, glass cards, counters, arrow labels, stickers, comment CTA, grade
- `assets/sfx/` — 68 real sound effects + 5 song previews cut from the reference reels (catalogue: `assets/sfx/README.md`)
- `assets/fonts/` — Clash Display, Archivo, Anton, Bebas Neue, Gabarito, Inter, Instrument Sans/Serif, Montserrat, Playfair, Poppins, Outfit (free licences included)
- `references/hooks.md` — hook rules, 11 hook types with templates, 18 Hinglish hooks for an art app, comment CTAs
- `references/sound.md` — event → sound table, text-animation sounds, music choice and levels, copyright rule
- `references/style.md` — pacing, caption styles, fonts, zoom, transitions, overlays, grade, layout
- `scripts/phone.py` — hand-held phone composite (Pexels green-screen clip + precomputed masks in `assets/phone/`)
- `scripts/probe.py`, `scripts/privacy_scan.py` — look at inputs; find private frames
- `scripts/voice.py` — word timings + pause tightening for a supplied voiceover
- `scripts/music.py` — music stem from a reference reel (demucs)
- `scripts/audio.py` — music bed, ducking, SFX library, mix
- `scripts/render.py` — preview sheets; parallel render, mux, verification strip
- `references/formats.md` — reel formats that worked, with timelines and what the user rejected
- `references/example_reel.py` — a complete small reel script to copy
- `references/fx_demo.py` + `fx_demo_mix.py` — every fx effect and paired sound in one 16 s test reel
- `references/reels/` — the 21 reference reels themselves (index in its README)
- `references/research/` — full notes from the 21 reference reels (read only when you need the detail)
