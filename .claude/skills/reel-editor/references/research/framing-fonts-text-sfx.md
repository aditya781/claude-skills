# notes_B — reels v08–v12 (framing, fonts, text animations ↔ SFX)

All sources are 720x1280. Positions below are converted to **1080x1920** (×1.5) and measured from extracted frames
(agentB_v08_strip.jpg, agentB_v09_strip.jpg), accuracy roughly ±20 px.
Transcripts (tr/v08–v12) did **not exist yet** when this was written (only v01, v02). Spoken lines are rebuilt from the
on-screen word-by-word captions, which follow the speech exactly.

---------------------------------------------------------------------------------------------------
## 1. Framing / safe zones (v08 "Everything has a space on screen", v09 = near-identical re-shoot of the same script)

### Script (v08 captions, verbatim, 2–3 words at a time)
"never have / your text / down here / instead / have it here / never put / your images / anywhere here / instead /
put them here / or here / and never put / anything / over here / or down here / because of / the buttons / and description /
this simple / template / your visuals / space on screen / content looks / more professional / wanna learn / more content /
strategies / then follow / the best marketer / in the world"
(v09 shows the same words one at a time: "YOUR / DOWN / INSTEAD / HAVE / NEVER / IMAGES / ANYWHERE / HERE / INSTEAD / IT /
HERE / HERE / AND / NEVER / ANYTHING / HERE / HERE / OF / BUTTON / DESCRIPTION / THIS / SIMPLE / TEMPLATES / GIVE / YOUR /
VISUALS / ON / SCREEN / SO / CONTENT / LOOKS / PROFESSIONAL / FOLLOW / CONTENT / STRATEGIES")

### Rule 0: camera distance and eye line (0–2.5 s)
- WRONG (red dashed horizontal line, 0–1.4 s): punched in too close, eyes at **y≈415 (v08) / 453 (v09) ≈ 22–24 %** of
  the height. The head nearly touches the top and there is no room for a headline.
- RIGHT (green dashed line, 1.5–2.5 s): wider framing, eyes at **y≈655 (v08) / 705 (v09) ≈ 34–37 %**, so roughly on the
  upper third line. The full head and shoulders sit in the middle column, leaving empty background above the head.

### Rule 1: unsafe zones (red overlays, 7.5–10.5 s), "never put your images anywhere here"
A red U-shaped frame, translucent ~50 % red, with thin brighter red edge lines:
| zone | v08 | v09 | use |
|---|---|---|---|
| top band | y 0–215 | y 0–156 | IG top bar / "Reels" header |
| left band | x 0–150 | x 0–136 | edge crop |
| right band | x 930–1080 | x 941–1080 | edge crop and action buttons |
| bottom band | y 1598–1920 (322 px) | y 1673–1920 (247 px) | caption, username, audio |

**Safe rectangle ≈ x 150–930, y 215–1600** (taking the stricter of the two reels).

### Rule 2: the button column (11.5–13.5 s), "never put anything over here or down here because of the buttons and description"
- Red L-shape: the right column **x ≈ 935–1080 from y ≈ 900 down** (the like/comment/share/remix stack) plus the whole
  bottom strip **y ≥ 1600** (description, username, audio ticker).
- Takeaway: the right edge is unsafe only in the lower half. In the upper half you can use full width down to the 150 px
  margins.

### Rule 3: the template (14–19 s), "this simple template [gives] your visuals space on screen so content looks more professional"
The final diagram has four stacked elements, all horizontally centred (centre x = 540):
1. **Top visual/headline box** (green dashed rectangle above the head):
   v08 at 8–10 s is the wide version, x 160–915, y 220–415. In the template it is x 285–790, y 225–410 (v08) /
   x 290–790, y 345–515 (v09). This is where "put them here" goes: images, logos, the profile card, the hook headline.
   It is only ~190 px tall and sits directly under the top unsafe band.
2. **Eye band** (solid translucent green bar over the eyes): y 615–715 (v08) / 675–760 (v09), x ≈ 200–880.
   Keep the face here and never cover it.
3. **Caption band** (translucent yellow/olive bar right under the chin): y 980–1120 (v08) / 1080–1190 (v09),
   x ≈ 136–916. Spoken captions live here; text is centred at **y ≈ 1050–1135 (55–59 %)**.
   "instead have it here" is shown at this height.
4. **Bottom visual box** (green dashed rectangle over the chest/torso): x 285–790, y 1157–1480 (v08) / 1213–1442 (v09).
   This is the second "or here" slot for images and B-roll cut-ins. It sits above the 1600 px danger line.

In the demonstration at 3.0–4.5 s the captions "never have / your text / down here" are deliberately shown in **red** in the
bottom zone (y ≈ 1500) to show the wrong placement. Then "instead / have it here" jumps back to the middle band in white.

### Caption styles used in these two reels
- v08: white, bold geometric sans (SF-Pro/Inter-like), all lowercase, 2–3 words per chunk, soft dark shadow, no box,
  ~48 px cap height at 1080 width. Placed in the caption band (y ≈ 1050).
- v09: ONE word per chunk, UPPERCASE, yellow (#F2C21B-ish) bold Poppins-like with a dark shadow, centred y ≈ 1135.
  During the template it sits on a yellow bar.
- End CTA: an IG profile card screenshot (avatar, name, posts/followers/following) dropped into the **top box** while the
  speaker says "then follow …" (v08 at 21.5 s, v10 at 14.0 s). This is a good reusable end-card pattern.

---------------------------------------------------------------------------------------------------
## 2. Fonts (v11 "12 best fonts for video hooks")

### Layout of v11
- A clone/split screen: the same speaker appears twice, left and right. The left clone points at the "Use This" column,
  the right one reacts.
- Header row at y ≈ 300 (1080x1920): **"Use This"** (yellow, left, x≈130) and **"For This"** (white, right).
  Both are bold Poppins-like with a drop shadow.
- **Progress bar**: 5 short dashes above the header (y ≈ 255, each ~110 px wide, ~50 px gaps). Each dash turns from white
  to yellow as each category is reached (1/5 … 5/5). This is a cheap retention device worth copying.
- Each font name is written **in its own font**, black on a white rectangular label chip (tight padding), stacked
  3 per category at the left (x ≈ 130, y ≈ 350–520). The category word pops in on the right in yellow bold.
- Ends with **"Comment "FONTS" for more"** (white, with "FONTS" in yellow) in the top area.

### Fonts shown (verbatim labels; categories in the order shown)
| # | label on screen | style seen | category ("For This") | free source | installed locally? |
|---|---|---|---|---|---|
| 1 | "Clash" | geometric grotesk, medium (likely **Clash Display/Clash Grotesk**, Indian Type Foundry) | **Hooks** | free on Fontshare (not Google) | no |
| 2 | "Vanguard" | high-contrast condensed serif, italic-ish (likely **Vanguard CF**; unsure) | Hooks | commercial (unsure); no Google font | no |
| 3 | "ARCHIVO" | heavy wide grotesk, caps (**Archivo** Black/Expanded) | Hooks | Google Fonts ✔ | no |
| 4 | "STEELFISH" | ultra-condensed bold caps (**Steelfish**, Typodermic) | **Carousel** | free from Typodermic (not Google) | no |
| 5 | "Haas Grotesk" | condensed/neo-grotesk bold (**Neue Haas Grotesk**) | Carousel | commercial; substitute: Helvetica / Helvetica Neue (installed) | substitute only |
| 6 | "tempting" | casual brush/handwritten script (**Tempting**, unsure of foundry) | Carousel | free for personal use (dafont-type), not Google; substitute: SignPainter (installed) | no |
| 7 | "Gabarito" | rounded geometric sans, bold | **Captions** | Google Fonts ✔ | no |
| 8 | "Instrument" | neutral grotesk (**Instrument Sans**) | Captions | Google Fonts ✔ | no |
| 9 | "Inter" | UI sans | Captions | Google Fonts ✔ | no (SF Pro `SFNS.ttf` is the closest installed) |
| 10 | "Montserrat" | geometric sans, extra-bold | **Educational** | Google Fonts ✔ | no |
| 11 | "Playfair Display" | high-contrast didone serif | Educational | Google Fonts ✔ | no |
| 12 | "poppins" | geometric sans, bold | Educational | Google Fonts ✔ | no |
| ✗ | **"Never"** (red): "Papyrus", "Arial", "Comic Sans" | — | avoid | — | all three installed (Papyrus.ttc, Arial*.ttf, Comic Sans MS*.ttf) |

Fonts the creators themselves use for the overlays: v11/v09 headers and captions look like **Poppins Bold/ExtraBold**;
v10/v12 "use this / with this" look like **Montserrat ExtraBold** (lowercase in v10, Title Case in v12). Moderately confident.

### Local availability (checked /System/Library/Fonts, /System/Library/Fonts/Supplemental, /Library/Fonts, ~/Library/Fonts)
- **None of the 12 recommended fonts are installed.** ~/Library/Fonts is empty or missing, and /Library/Fonts holds only Arial Unicode.
- Useful installed fallbacks: `Helvetica.ttc`, `HelveticaNeue.ttc` (for Haas), `Avenir Next.ttc` / `Avenir Next Condensed.ttc`
  (for Montserrat/Poppins-ish), `Futura.ttc` (geometric hook), `Impact.ttf` and `Arial Black.ttf` (heavy hooks, a
  Steelfish/Archivo stand-in), `SignPainter.ttc` (for "tempting"), `SFNS.ttf` and `SFCompact*.ttf` (for Inter), `SFNSRounded.ttf` (for Gabarito).
- In this repo: `/Users/adityasonawane/Desktop/personal-projects/art/store-listing/v3-source/Outfit_{500Medium,600SemiBold,700Bold,800ExtraBold}.ttf`.
  Outfit is a geometric Google font, close to Gabarito/Poppins, and is the best on-disk option for captions and hooks right now.
- Nothing was downloaded. Google Fonts download candidates if wanted: Archivo, Gabarito, Instrument Sans, Inter, Montserrat,
  Playfair Display, Poppins.

---------------------------------------------------------------------------------------------------
## 3. Text animation ↔ sound pairings (v10 and v12; both use CapCut text-animation presets)

Format of both reels: header "use this" + "with this" (v10) or "With This" + "Use This" (v12). A dark rounded preset tile
showing "ABC123" with the preset name under it appears first. Then the sound appears as a CapCut-sound or music card
(title · length · author). Then the animation plays big on "TEXT" at y ≈ 450–700 (1080 scale) **with the sound starting on the
same frame**. Sound length ≈ animation length (0.4–1.0 s). Timings and spectra come from agentB_v10_spec.png / agentB_v12_spec.png.

| reel @t | animation preset (verbatim) | what it looks like | sound card (verbatim) | measured sound character | how to make it ourselves |
|---|---|---|---|---|---|
| v10 @2.7–3.3 | **"Random Typewriter"** | letters of TEXT appear one at a time in **random order**, each fading in (frames show "D"→"TD"→"TET"→"TEXT"; the first frames show stray letters) | **"Mobile phone keyboard fast typing soun…" 00:06 · Hertz Box Music** | ~7 discrete taps in 0.6 s, each a short broadband click with a tonal component at ~1.9 kHz | one click per revealed letter: 8–15 ms noise burst × exp decay (τ≈4 ms) + 1.8–2.2 kHz sine ping (τ≈8 ms), jitter pitch ±10 %, interval = letter-reveal interval |
| v10 @6.4–6.9 | **"Squeeze"** | letters squashed/stretched with gaps ("TE  X") that snap together into TEXT | **"[Raw recording] The grip of rubber grips" 00:01 · uuUuu Recordings** | ~0.5 s dense mid/high squeaky friction noise (1–8 kHz) | band-passed noise (1.5–5 kHz) with a fast tremolo at 30–60 Hz plus a resonant sweep (stretched rubber squeak); or a real rubber-squeak sample |
| v10 @10.0–10.4 | **"Stretch In"** (premium ◆) | the word enters horizontally over-stretched (X very wide) and springs back to normal width | **"Monitor character display pi pi pi pi loop…" 00:01 · Ryusuke Ubukata** | ~8 very short high beeps ("pi-pi-pi") in 0.4 s, energy in 5–12 kHz bands | square/sine beeps 25 ms on / 25 ms off at ~3–4 kHz with harmonics, ~8 beeps, slight high-pass |
| v10 @13.3–13.8 | **"Flicker"** | opacity flickers on and off (half-transparent frames) before the text settles | **"Glitch sound that matches the sound log…" 00:01 · Y8MD** | ~0.5 s broadband glitch with a strong sub/low (<100 Hz) body and choppy gating | white noise + 60–90 Hz buzz, hard-gated at random 20–60 ms segments, bit-crush; gate in sync with the opacity flicker |
| v12 @2.9–4.5 | **"VHS Error"** | RGB-split / chromatic-aberration slices; letters arrive as rainbow blocks, jitter, then clean white heavy-sans TEXT | **"Mechanical noise" · Y8MD · 00:03** | ~1.5 s dense, noisy, rapidly modulated mechanical rattle across the whole band | noise through a comb or ring-mod at ~30–80 Hz, randomized amplitude steps every 30–50 ms; or tape-stop/VHS static samples |
| v12 @7.1–8.1 | **"Font Change 3"** | the same word swaps through several fonts (heavy sans → serif → brush script) on each step | **"Click (camera shutter burst)" · LEOPARD · 00:02** | ~10 evenly spaced broadband clicks in ~0.9 s (≈11/s), one per font swap | shutter click = two 3–5 ms noise bursts 20–30 ms apart (mirror up/down), HP 800 Hz; **one click per font change** |
| v12 @11.0–12.0 | **"Relentless Typing"** | ">" "<" brackets with a cursor "\|" type the word out between them (">F<" → ">FOLLOW<"), terminal style | **"KANT app scroll sound" · KANT TAKEUCHI · 00:02** | a fast tick train (~20 ticks/s) with a clear tonal ping at ~1.3 kHz | 2 ms click + 1.3 kHz sine (τ≈5 ms) repeated every 40–50 ms for the length of the typing |
| v12 @15.2–16.0 | **"Random Rise"** | letters rise from below at random staggered times to form TEXT ("TEXт" with the last letter still low) | **"Deep woosh" · 00:04** | ~0.8 s low/mid swell (energy < 700 Hz) rising to a peak, then a fade | pink noise → low-pass sweeping 200→1500→300 Hz with an amplitude swell (attack 0.4 s, release 0.4 s) + optional sub sine 50→80 Hz |
| v12 @16.5–17.4 | (outro) "Follow For More" in yellow rises letter by letter | — | none shown | a sustained ~3 kHz tone appears (sparkle/ding?), uncertain | soft sine bell at 3 kHz with a 0.6 s decay |

General rule they teach (v12 caption: "Your text animations are only half the edit. The right sound effects bring them to
life"): **match the sound's texture to the motion's texture.** Per-letter reveal gets per-letter clicks. Glitch/VHS gets
noise and rattle. Stretch/elastic gets rubber squeak or beeps. Rise/slide gets a woosh. Font swaps get shutter clicks.
Start the sound on the same frame as the animation, and make the sound about as long as the motion. v12 keeps a quiet music bed
underneath (low-frequency energy runs through the whole spectrogram). v10 has no music bed.

---------------------------------------------------------------------------------------------------
## 4. v10 "Save and share for your next reel" — what it teaches concretely
It is the same text-animation ↔ SFX lesson as v12, using CapCut presets and CapCut library sounds:
1. Random Typewriter ↔ phone-keyboard fast typing
2. Squeeze ↔ rubber-grip squeak
3. Stretch In ↔ "pi pi pi" monitor character beeps
4. Flicker ↔ glitch sound

The demo word is always "TEXT" in a warm-yellow (#F3D58A-ish) extra-bold geometric sans, centred at y ≈ 450 (1080 scale),
on a heavily blurred background of the speaker's room (background blur + speaker cut-out). Structure per pair (~3.5 s):
show the preset tile (0.5 s) → show the sound card (1 s) → full-screen demo of the animation with the sound (1 s) → next.
CTA: the IG profile card in the top zone ("katihaim", 14.0 s).
The format itself is reusable: "use this / with this" two-column header plus tiles is a high-save list format.

---------------------------------------------------------------------------------------------------
## 5. Techniques to adopt (implementable in PIL/OpenCV/ffmpeg at 1080x1920)

1. **Safe-zone constants**: `SAFE = (x0=150, y0=220, x1=930, y1=1600)`. Also forbid `x>930 and y>900` (the button column).
   Add an assert/debug overlay that draws these red zones translucent (like v08) for previews.
2. **Layout slots** (centre x 540):
   - `HEADLINE_BOX = (285..790, 225..515)`: hook text, logo, profile card. Can widen to 160..915 if nothing sits on the right.
   - `EYE_LINE_Y ≈ 650–700`: when cropping or zooming speaker footage, scale and translate so the eyes land here (about 35 %),
     not at 22 %.
   - `CAPTION_Y ≈ 1050–1135` (centre), max width 780 px (x 150–930).
   - `BROLL_BOX = (285..790, 1160..1480)`: phone composite, product, screenshot cut-ins (over the torso).
3. **Face-aware crop**: detect the face (OpenCV Haar/DNN), compute the eye y, choose zoom and offset so the eye y sits at about 0.35·H
   and the head top is below y≈350 so the headline box stays clear.
4. **Caption chunker**: 1 word (v09, uppercase, yellow #F2C21B + black shadow) or 2–3 words (v08, lowercase white + shadow).
   Demonstrate "wrong" placement only for jokes. Optional highlight bar behind key phrases (translucent yellow, full caption-band width).
5. **Progress dashes** (v11): N dashes, 110x6 px, 50 px gap, centred at y≈255, filled yellow as list items advance.
6. **Font-label chips** (v11): text in its own font, black on a white rectangle with 10–14 px padding, left-aligned stack.
7. **"Use this / With this" two-column header** at y≈300 (left x≈80–130, right ending x≈1000) with tiles under it at y≈400–650.
   Left word yellow, right word white, heavy sans with a 4–6 px soft drop shadow.
8. **Text animation library with paired SFX** (one function per row in §3): random-typewriter (random letter order + per-letter
   tick), squeeze, stretch-in (scaleX 2.5→1 with overshoot), flicker (opacity random 0/0.4/1 for 0.4 s), VHS error (RGB channel
   offsets ±12 px + horizontal slice displacement), font-change cycling (swap the font every ~90 ms + shutter click),
   relentless typing (">" + text[:k] + "|" + "<" + tick), random rise (per-letter y offset 120→0 px with random delays
   0–300 ms, ease-out + deep woosh). Sound onset = animation onset frame. Keep each SFX −6 to −10 dB under the voice and duck
   the music bed −8 dB during it.
9. **SFX synthesis** (numpy/soundfile or ffmpeg `aevalsrc`/`anoisesrc` + `lowpass`/`bandpass`/`afade`): recipes in §3.
   Example tick: `aevalsrc='sin(2*PI*1900*t)*exp(-t/0.008)+0.5*(random(0)*2-1)*exp(-t/0.004)':d=0.04`.
   Example woosh: `anoisesrc=c=pink:d=0.8,lowpass=f=900,afade=t=in:d=0.4,afade=t=out:st=0.4:d=0.4`.
   (System python has no numpy. Use ffmpeg filters or a venv.)
10. **Follow CTA**: drop an IG-profile-style card (avatar, handle, stats) into the headline box during the "follow" line, or end with
    "Follow For More" in yellow using random-rise, or "Comment "WORD" for more" with the keyword in yellow.
11. **Fonts to use now** (no downloads): Outfit (repo) for captions and hooks; Impact or Arial Black for condensed-heavy hooks;
    Futura and Avenir Next for clean geometric hooks; Helvetica Neue for Haas looks; SignPainter for script accents. Never Papyrus, Arial
    or Comic Sans as the primary look.
