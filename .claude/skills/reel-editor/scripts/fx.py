"""Editing effects learned from reference reels (before/after edits, text-animation + SFX guides).

    from fx import *
All functions return PIL RGBA layers (or modify a frame) for a given local time, so a reel script stays a pure
function of t. Each text animation has a paired sound in ANIM_SFX — call audio.Mix.anim(kind, t, ...) with the
same start time so sound and motion begin on the same frame (the rule every SFX guide repeats).
"""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from kit import W, H, font, emoji, put, ease, cl, lerp, YEL, INK, Wh, LAYOUT, rounded, to_im

ACCENTS = dict(yellow=(245, 224, 58), cyan=(63, 240, 224), lime=(217, 245, 58), magenta=(224, 64, 251),
               red=(255, 59, 59), orange=(255, 150, 40), lavender=(201, 182, 255), green=(57, 231, 95))

def _txt(s, f, fill, stroke=0, sc=(8, 8, 12), pad=40):
    b = f.getbbox(s, stroke_width=stroke); w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc)
    return im

def glow(layer, color, radius=22, strength=.65):
    """Outer glow in `color` behind a text/icon layer (neon keyword look)."""
    a = layer.getchannel('A').filter(ImageFilter.GaussianBlur(radius)); g = Image.new('RGBA', layer.size, color + (0,))
    g.putalpha(a.point(lambda v: int(min(255, v * strength * 2)))); out = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    out.alpha_composite(g); out.alpha_composite(layer); return out

def shadow(layer, off=(0, 6), radius=8, alpha=150):
    sh = Image.new('RGBA', (layer.width + 40, layer.height + 40), (0, 0, 0, 0)); m = layer.getchannel('A').point(lambda v: v * alpha // 255)
    blk = Image.new('RGBA', layer.size, (0, 0, 0, 255)); blk.putalpha(m); sh.alpha_composite(blk, (20 + off[0], 20 + off[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(radius)); sh.alpha_composite(layer, (20, 20)); return sh

def pop_in(layer, t, dur=.2, s0=1.25, blur0=8):
    """Keyword entrance: scale s0→1 with blur→sharp over `dur` s, ease-out (before/after reels' signature move)."""
    u = ease(t / dur)
    if u >= 1: return layer
    s = lerp(s0, 1, u); L = layer.resize((max(1, round(layer.width * s)), max(1, round(layer.height * s))), Image.BILINEAR)
    b = blur0 * (1 - u)
    if b > .5: L = L.filter(ImageFilter.GaussianBlur(b))
    L.putalpha(L.getchannel('A').point(lambda v: int(v * min(1, u * 1.6)))); return L

# ---------------- captions ----------------
def keyword_caption(helper, keyword, t, below=None, color='yellow', kw_font='anton', kw_size=170,
                    helper_font='poppins', helper_size=46, word_dt=.07, kw_delay=None, maxw=820):
    """Two-tier caption (the dominant 'after' style): small helper words appear one by one above ONE big glowing
    keyword that pops in. t = seconds since the phrase started. Returns an RGBA block; centre it at LAYOUT['caption_y']
    (talking head) or y≈330 (footage with no face). Negative words → color='red'."""
    col = ACCENTS.get(color, color); hw = helper.split() if helper else []
    kd = kw_delay if kw_delay is not None else len(hw) * word_dt
    parts = []
    if hw:
        k = min(len(hw), int(t / word_dt) + 1); hs = _txt(' '.join(hw[:k]), font(helper_font, helper_size), Wh, 3)
        full = _txt(' '.join(hw), font(helper_font, helper_size), Wh, 3); parts.append((hs, full.size))
    kwl = None
    if t >= kd:
        f = font(kw_font, kw_size); s = keyword.upper() if kw_font in ('anton', 'bebas') else keyword
        while f.getlength(s) > maxw and kw_size > 60: kw_size -= 8; f = font(kw_font, kw_size)
        kwl = pop_in(glow(_txt(s, f, col, 4), col, 24, .55), t - kd)
        kfull = glow(_txt(s, f, col, 4), col, 24, .55).size
    else: kfull = (10, round(kw_size * 1.2))
    bl = _txt(below, font(helper_font, round(helper_size * .8)), Wh, 3) if below and t >= kd + .15 else None
    Wd = max([p[1][0] for p in parts] + [kfull[0], bl.width if bl else 0]); Ht = sum(p[1][1] for p in parts) + kfull[1] - 40 + (bl.height - 30 if bl else 0)
    out = Image.new('RGBA', (Wd, Ht), (0, 0, 0, 0)); y = 0
    for img, sz in parts: out.alpha_composite(img, ((Wd - sz[0]) // 2, y)); y += sz[1] - 50
    if kwl: out.alpha_composite(kwl, ((Wd - kwl.width) // 2, y + (kfull[1] - kwl.height) // 2))
    y += kfull[1] - 40
    if bl: out.alpha_composite(bl, ((Wd - bl.width) // 2, y))
    return out

def word_caption(words, t, times, size=72, family='poppins', color=Wh, hi=None, hi_color=YEL, upper=True):
    """One word at a time (v09 style). words/times parallel lists (from voice.py); hi = set of words to colour."""
    k = max([i for i, s in enumerate(times) if s <= t] or [-1])
    if k < 0: return None
    w = words[k]; s = w.upper() if upper else w; L = _txt(s, font(family, size), hi_color if hi and w.lower().strip('.,!?') in hi else color, 6)
    return pop_in(L, t - times[k], .1, 1.15, 3)

# ---------------- text animations (each has a paired sound: ANIM_SFX) ----------------
ANIM_SFX = {'typewriter': 'typing', 'random_typewriter': 'typing', 'random_rise': 'deep_whoosh', 'stretch_in': 'beeps',
            'flicker': 'glitch', 'vhs': 'mechanical', 'font_change': 'shutter_burst', 'squeeze': 'squeak',
            'pop': 'pop', 'terminal': 'ticks', 'slam': 'boom'}
ANIM_DUR = {'typewriter': .6, 'random_typewriter': .6, 'random_rise': .8, 'stretch_in': .45, 'flicker': .5, 'vhs': 1.2,
            'font_change': .9, 'squeeze': .5, 'pop': .2, 'terminal': .9, 'slam': .25}

def animate(kind, text, t, size=150, color=YEL, family='montserrat', stroke=6, seed=1):
    """Animated word/phrase layer at local time t (0 = start). Holds the final state after ANIM_DUR[kind]."""
    f = font(family, size); d = ANIM_DUR[kind]; u = cl(t / d); n = len(text); rnd = random.Random(seed)
    full = _txt(text, f, color, stroke)
    if kind == 'pop': return pop_in(full, t, d)
    if kind == 'slam': return pop_in(full, t, d, 2.2, 14)
    if kind in ('typewriter', 'random_typewriter', 'terminal'):
        order = list(range(n))
        if kind == 'random_typewriter': rnd.shuffle(order)
        k = int(u * n + 1e-6) if u < 1 else n; shown = set(order[:k])
        s = ''.join(c if i in shown else ' ' for i, c in enumerate(text))
        if kind == 'terminal': s = '>' + text[:k] + ('|' if (t * 4) % 1 < .5 or u < 1 else ' ') + '<'
        L = Image.new('RGBA', full.size if kind != 'terminal' else _txt('>' + text + '|<', f, color, stroke).size, (0, 0, 0, 0))
        L.alpha_composite(_txt(s, f, color, stroke)); return L
    if kind == 'random_rise':
        L = Image.new('RGBA', (full.width, full.height + size), (0, 0, 0, 0)); x = 40
        for i, c in enumerate(text):
            dl = rnd.random() * .35; v = ease((t - dl) / (d - .35)); g = _txt(c, f, color, stroke)
            if v > 0:
                g.putalpha(g.getchannel('A').point(lambda a: int(a * v))); L.alpha_composite(g, (x - 40, round(size * (1 - v))))
            x += round(f.getlength(c))
        return L
    if kind == 'stretch_in':   # over-stretched horizontally, springs back with a small overshoot
        sx = 1 + 1.6 * (1 - u) ** 2 - .08 * math.sin(u * math.pi) * (u < 1)
        return full.resize((max(1, round(full.width * sx)), full.height), Image.BILINEAR)
    if kind == 'squeeze':      # letters spread apart, snap together
        gap = size * .45 * (1 - ease(u)); L = Image.new('RGBA', (round(full.width + gap * n), full.height), (0, 0, 0, 0)); x = 40
        for c in text:
            L.alpha_composite(_txt(c, f, color, stroke), (round(x) - 40, 0)); x += f.getlength(c) + gap
        return L
    if kind == 'flicker':
        if u >= 1: return full
        a = rnd.choice([0, .35, 1]) if int(t * 30) % 2 else (0, .35, 1)[int(t * 30) % 3]; L = full.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * a))); return L
    if kind == 'vhs':          # RGB split + horizontal slice jitter that settles
        if u >= 1: return full
        k = (1 - u) * 14; r, g, b, a = full.split(); z = Image.new('L', full.size, 0)
        R = Image.merge('RGBA', (r, z, z, a)); B = Image.merge('RGBA', (z, z, b, a)); G = Image.merge('RGBA', (z, g, z, a))
        out = Image.new('RGBA', (full.width + 40, full.height), (0, 0, 0, 0))
        out.alpha_composite(R, (20 + round(k), 0)); out = ImageChops.add(out, Image.new('RGBA', out.size, (0, 0, 0, 0)))
        tmp = Image.new('RGBA', out.size, (0, 0, 0, 0)); tmp.alpha_composite(G, (20, 0)); out = ImageChops.lighter(out, tmp)
        tmp = Image.new('RGBA', out.size, (0, 0, 0, 0)); tmp.alpha_composite(B, (20 - round(k), 0)); out = ImageChops.lighter(out, tmp)
        arr = np.array(out); hh = arr.shape[0]
        for _ in range(int(6 * (1 - u)) + 1):
            y0 = rnd.randrange(0, hh - 8); y1 = min(hh, y0 + rnd.randrange(6, 30)); arr[y0:y1] = np.roll(arr[y0:y1], rnd.randrange(-30, 30), 1)
        return Image.fromarray(arr)
    if kind == 'font_change':  # swaps family every ~90 ms, lands on the requested one
        fams = ['anton', 'playfair-italic', 'clash-bold', 'serif-italic', 'archivo-black', 'gabarito']
        if u >= 1: return full
        fam = fams[int(t / .09) % len(fams)]; return _txt(text, font(fam, size), color, stroke)
    raise ValueError(kind)

def anim_events(kind, t0, text=''):
    """Times (s) at which the paired sound should fire for an animation starting at t0 — e.g. one tick per letter."""
    d = ANIM_DUR[kind]; n = max(1, len(text.replace(' ', '')))
    if kind in ('typewriter', 'random_typewriter', 'terminal'): return [t0 + d * i / n for i in range(n)]
    if kind == 'font_change': return [t0 + .09 * i for i in range(int(d / .09))]
    return [t0]

# ---------------- transitions (2–6 frame accents on a cut) ----------------
def transition(kind, im, u, color=YEL, seed=3):
    """Apply a short accent to frame `im` (RGBA) at progress u∈[0,1] (use ~0.15–0.2 s centred on the cut).
    kinds: pixel_blocks, light_sweep, flash, gradient_flash, invert, light_leak, letterbox_open."""
    if u < 0 or u > 1: return im
    im = im.convert('RGBA'); o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); tri = 1 - abs(2 * u - 1)
    if kind == 'pixel_blocks':
        rnd = random.Random(seed + int(u * 6)); s = 64
        for _ in range(int(90 * tri)):
            x, y = rnd.randrange(0, W, s), rnd.randrange(0, H, s); d.rectangle([x, y, x + s, y + s], fill=color + (230,))
    elif kind == 'light_sweep':
        x = lerp(-600, W + 600, u); band = Image.new('L', (W, H), 0); ImageDraw.Draw(band).polygon([(x - 120, 0), (x + 120, 0), (x - 380, H), (x - 620, H)], fill=210)
        band = band.filter(ImageFilter.GaussianBlur(40)); o = Image.new('RGBA', (W, H), (255, 255, 255, 0)); o.putalpha(band)
    elif kind == 'flash': o = Image.new('RGBA', (W, H), (255, 255, 255, int(230 * tri)))
    elif kind == 'gradient_flash':
        yy = np.linspace(0, 1, H)[:, None]; g = np.zeros((H, W, 4), np.uint8); c1, c2 = np.array([255, 70, 160]), np.array([255, 150, 40])
        g[..., :3] = (c1 * (1 - yy[..., None]) + c2 * yy[..., None]).astype(np.uint8)[:, :1].repeat(W, 1); g[..., 3] = int(235 * tri); o = Image.fromarray(g)
    elif kind == 'invert':
        if tri > .5: r, g, b, a = im.split(); return Image.merge('RGBA', (*[ImageChops.invert(c) for c in (r, g, b)], a))
        return im
    elif kind == 'light_leak':
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse([-300, -200, 700, 900], fill=color + (int(200 * tri),))
        o = L.filter(ImageFilter.GaussianBlur(160))
    elif kind == 'letterbox_open':   # hook: bars cover top/bottom ~19%, slide away (use u over ~0.5 s from frame 0)
        b = round(H * .19 * (1 - ease((u - .7) / .3)) if u > .7 else H * .19); d.rectangle([0, 0, W, b], fill=(0, 0, 0, 255)); d.rectangle([0, H - b, W, H], fill=(0, 0, 0, 255))
    else: raise ValueError(kind)
    out = im.copy(); out.alpha_composite(o); return out

def focus_brackets(im, box, color=YEL, u=1.0, L=60, w=7):
    """Four corner brackets around box (x0,y0,x1,y1) — 'camera focus' on a face/object; they close in as u→1."""
    x0, y0, x1, y1 = box; m = 40 * (1 - ease(u)); x0 -= m; y0 -= m; x1 += m; y1 += m; d = ImageDraw.Draw(im)
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=color, width=w); d.line([(x, y), (x, y + sy * L)], fill=color, width=w)
    return im

# ---------------- overlays ----------------
def glass_card(w, h, content=None, r=28, tint=(255, 255, 255), fill_a=40, bg=None, pos=None):
    """Frosted UI card. Pass bg (the frame under it, RGBA) + pos (x,y) for real backdrop blur."""
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    if bg is not None and pos is not None:
        blur = bg.crop((pos[0], pos[1], pos[0] + w, pos[1] + h)).filter(ImageFilter.GaussianBlur(20)); card.paste(blur, (0, 0), m)
    ov = Image.new('RGBA', (w, h), tint + (fill_a,)); card.paste(ov, (0, 0), Image.composite(ov, Image.new('RGBA', (w, h)), m).getchannel('A'))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, outline=(255, 255, 255, 90), width=2)
    if content is not None: card.alpha_composite(content, ((w - content.width) // 2, (h - content.height) // 2))
    return shadow(card, (0, 10), 18, 110)

def slide_up(layer, t, dist=40, dur=.2):
    """Card entrance: slide up `dist` px + fade in. Returns (layer_with_alpha, y_offset)."""
    u = ease(t / dur); L = layer.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * u))); return L, round(dist * (1 - u))

def counter(a, b, t, dur=.8, size=150, color='yellow', family='anton', prefix='', suffix=''):
    """Count-up number with glow (downloads, drawings made, minutes saved)."""
    col = ACCENTS.get(color, color); v = round(lerp(a, b, ease(t / dur))); s = f'{prefix}{v:,}{suffix}'
    return glow(_txt(s, font(family, size), col, 4), col, 20, .5)

def label_arrow(im, text, at, frm, t, color='red', size=44):
    """Pill label at `frm` with a dashed arrow to point `at` (e.g. 'Proportions sahi ✅' pointing at the eyes)."""
    col = ACCENTS.get(color, color); u = ease(t / .25)
    if u <= 0: return im
    d = ImageDraw.Draw(im); n = 14
    for i in range(int(n * u)):
        if i % 2 == 0:
            a0, a1 = i / n, (i + 1) / n; d.line([(lerp(frm[0], at[0], a0), lerp(frm[1], at[1], a0)), (lerp(frm[0], at[0], a1), lerp(frm[1], at[1], a1))], fill=col, width=6)
    p = _txt(text, font('poppins', size), Wh, 0, pad=22); bgp = Image.new('RGBA', p.size, (0, 0, 0, 0)); ImageDraw.Draw(bgp).rounded_rectangle([0, 0, p.width - 1, p.height - 1], radius=p.height // 2, fill=col + (235,))
    bgp.alpha_composite(p); put(im, bgp, frm[0], frm[1], u); return im

def highlighter(text, t, size=56, family='poppins', fg=INK, bg=YEL):
    """Text with a marker box wiping in behind it left→right over 0.2 s."""
    T = _txt(text, font(family, size), fg, 0, pad=24); B = Image.new('RGBA', T.size, (0, 0, 0, 0))
    ImageDraw.Draw(B).rectangle([0, 10, round(T.width * ease(t / .2)), T.height - 10], fill=bg + (255,)); B.alpha_composite(T); return B

def progress_dashes(n, k, y=255, w=110, gap=50, on=YEL, off=(255, 255, 255, 140)):
    """List-progress bar (fonts reel): n dashes, the first k filled. Paste at (0,0)."""
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x0 = (W - (n * w + (n - 1) * gap)) // 2
    for i in range(n): d.rounded_rectangle([x0 + i * (w + gap), y, x0 + i * (w + gap) + w, y + 8], radius=4, fill=on if i < k else off)
    return L

def sticker(char, t, size=150, bob=True):
    """Emoji sticker that pops in then floats gently (emotion words: 😩 ⚠ 👑 🔥)."""
    L = pop_in(emoji(char, size), t, .2, .3, 0)
    return L, (round(6 * math.sin(t * 5)) if bob and t > .2 else 0)

def comment_cta(keyword, size=64):
    """'Comment "GRID" for …' line — every reference reel ends with a comment-keyword CTA."""
    a = _txt('Comment', font('poppins', size), Wh, 5); b = _txt(f'"{keyword}"', font('poppins-black', size), YEL, 5)
    L = Image.new('RGBA', (a.width + b.width - 50, max(a.height, b.height)), (0, 0, 0, 0)); L.alpha_composite(a, (0, 0)); L.alpha_composite(b, (a.width - 50, 0)); return L

# ---------------- grade (camera footage only — never grade app screens) ----------------
def grade(a, tint=(150, 90, 255), strength=.18, contrast=1.08, vignette=.35):
    """Brand-colour split tone in the shadows + contrast + soft vignette (the 'after' look). a = RGB uint8."""
    f = a.astype(np.float32) / 255.; lum = f.mean(2, keepdims=True); sh = (1 - lum) ** 2
    f = f * (1 - strength * sh) + (np.array(tint, np.float32) / 255.) * strength * sh
    f = np.clip((f - .5) * contrast + .5, 0, 1)
    if vignette:
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); r = np.hypot((xx / a.shape[1] - .5) / .7, (yy / a.shape[0] - .5) / .85)
        f *= (1 - vignette * np.clip(r - .45, 0, 1) ** 1.5)[..., None]
    return (f * 255).astype(np.uint8)

def bw(a, keep=.0):
    """Desaturate b-roll for a fast 'list of actions' montage, so the coloured main footage pops on return."""
    g = a.mean(2, keepdims=True); return (a * keep + g * (1 - keep)).astype(np.uint8)

# =====================================================================================================
# "After box" toolkit — learned from the before/after editing reel v02 (references/reels/v02_*):
# giant words behind the subject, arc text, tilted mixed-type words, paper collage with handwritten notes,
# shards, clones, UI search bar typing, tilted card stacks, ring swoosh, whip/zoom blur, glowing logo reveal.
# Palette there: black / white / red. Use RED2 for the accent.
# =====================================================================================================
RED2 = (214, 28, 48)
HAND = lambda size: __import__('PIL.ImageFont', fromlist=['x']).truetype('/System/Library/Fonts/Noteworthy.ttc', size, index=1)

def tilted(parts, size, angle=-10, stroke=7, t=None, word_dt=.12):
    """Mixed-type tilted words, e.g. tilted([('kahan', 'serif'), ('se', 'sans')], 90).
    Dark backgrounds: 'sans' (white heavy) + 'gold' (yellow italic) or 'red'. Light paper: 'black' + 'serif' (red italic).
    Light text gets a dark outline, dark text a white one, so it reads on any background. t: reveal part by part."""
    sty = {'sans': ('poppins-black', Wh), 'serif': ('playfair-italic', RED2), 'red': ('poppins-black', RED2), 'white-serif': ('playfair-italic', Wh),
           'gold': ('playfair-italic', YEL), 'gold-sans': ('poppins-black', YEL), 'black': ('poppins-black', (18, 18, 22)), 'black-serif': ('playfair-italic', (18, 18, 22))}
    def one(w, s_):
        fam, col = sty[s_]; lum = sum(col[:3]) / 3; sc = (8, 8, 12) if lum > 110 or s_ in ('red', 'serif') else (255, 255, 255)
        return _txt(w, font(fam, size), col, stroke, sc, pad=12)
    ims = [one(w, s_) for w, s_ in parts]; k = len(ims) if t is None else max(0, min(len(ims), int(t / word_dt) + 1))
    L = Image.new('RGBA', (sum(i.width for i in ims) + 10 * len(ims), max(i.height for i in ims)), (0, 0, 0, 0)); x = 0
    for j, i in enumerate(ims):
        if j < k:
            u = 1 if t is None else ease((t - j * word_dt) / .12); g = i if u >= 1 else i.resize((max(1, round(i.width * (1.3 - .3 * u))), max(1, round(i.height * (1.3 - .3 * u)))))
            L.alpha_composite(g if g.size == i.size else g.crop(((g.width - i.width) // 2, (g.height - i.height) // 2, (g.width + i.width) // 2, (g.height + i.height) // 2)), (x, (L.height - i.height) // 2))
        x += i.width - 8
    return shadow(L.rotate(-angle, Image.BICUBIC, expand=True), (0, 8), 12, 170)

def giant(word, size=420, color=RED2, family='anton'):
    """The giant condensed word that sits BEHIND the subject."""
    return _txt(word.upper(), font(family, size), color, 0, pad=10)

def behind(base_rgb, mask, layer, xy, alpha=1.0):
    """Composite `layer` between background and subject: base -> layer -> subject(mask). mask: float HxW 0..1."""
    im = to_im_(base_rgb); L = layer
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(L, (round(xy[0] - L.width / 2), round(xy[1] - L.height / 2)))
    subj = Image.fromarray(base_rgb).convert('RGBA'); subj.putalpha(Image.fromarray((np.clip(mask, 0, 1) * 255).astype(np.uint8)))
    im.alpha_composite(subj); return im
def to_im_(a): return Image.fromarray(a).convert('RGBA')

def paper_mask(rgb, feather=3, hull=True):
    """Mask of a sheet of paper (bright, low saturation, largest blob) — the 'subject' for drawing footage."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV); m = ((hsv[..., 1] < 70) & (hsv[..., 2] > 150)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return np.zeros(rgb.shape[:2], np.float32)
    k = 1 + np.argmax(st[1:, 4]); m = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); c = max(cnts, key=cv2.contourArea); f = np.zeros_like(m)
    cv2.drawContours(f, [cv2.convexHull(c) if hull else c], -1, 1, -1)   # hull=True fills the dark drawing inside a sheet
    return cv2.GaussianBlur(f.astype(np.float32), (0, 0), feather)

def arc_text(text_, size, radius, color=Wh, family='poppins-black', start=-60, span=None, below=False, t=None, word_dt=.05):
    """Text along a circular arc (over a head/object: below=False; under it: below=True). If t is given, letters
    appear one by one. Returns a square RGBA layer of side 2*(radius+size); centre it on the arc centre."""
    f = font(family, size); R_ = radius + size; L = Image.new('RGBA', (2 * R_, 2 * R_), (0, 0, 0, 0))
    widths = [f.getlength(c) for c in text_]; total = sum(widths); span = span or math.degrees(total / radius) ; a = -span / 2 if span else start
    a0 = -90 - span / 2 if not below else 90 + span / 2; ang = a0; shown = len(text_) if t is None else int(max(0, t) / word_dt)
    for i, (c, w) in enumerate(zip(text_, widths)):
        da = math.degrees(w / radius) * (1 if not below else -1); mid = math.radians(ang + da / 2)
        if i < shown and c != ' ':
            g = _txt(c, f, color, 3, pad=8); g = g.rotate(-(math.degrees(mid) + 90) if not below else -(math.degrees(mid) - 90), Image.BICUBIC, expand=True)
            x = R_ + radius * math.cos(mid); y = R_ + radius * math.sin(mid); L.alpha_composite(g, (round(x - g.width / 2), round(y - g.height / 2)))
        ang += da
    return L

def cutout_sticker(rgb, mask, border=14, angle=0):
    """Cut an object out (mask 0..1) with a white sticker border + shadow — the paper-collage look."""
    a = (np.clip(mask, 0, 1) * 255).astype(np.uint8); ys, xs = np.where(a > 30)
    if not len(xs): return Image.new('RGBA', (10, 10))
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); crop = rgb[y0:y1 + 1, x0:x1 + 1]; m = a[y0:y1 + 1, x0:x1 + 1]
    pad = border * 2; M = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT); C_ = cv2.copyMakeBorder(crop, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    wb = cv2.dilate(M, np.ones((border * 2 + 1, border * 2 + 1), np.uint8)); S = Image.new('RGBA', (M.shape[1], M.shape[0]), (255, 255, 255, 0)); S.putalpha(Image.fromarray(wb))
    obj = Image.fromarray(C_).convert('RGBA'); obj.putalpha(Image.fromarray(M)); S.alpha_composite(obj)
    return shadow(S.rotate(angle, Image.BICUBIC, expand=True), (0, 10), 14, 150)

def hand_note(text_, at, frm, im, t, color=(30, 30, 30), size=56, plate=False):
    """Handwritten annotation with a hand-drawn curved arrow (collage notes)."""
    u = ease(t / .3)
    if u <= 0: return im
    d = ImageDraw.Draw(im); pts = []
    for k in range(21):
        s = k / 20 * u; mx, my = (frm[0] + at[0]) / 2 + 60, (frm[1] + at[1]) / 2 - 40
        x = (1 - s) ** 2 * frm[0] + 2 * (1 - s) * s * mx + s * s * at[0]; y = (1 - s) ** 2 * frm[1] + 2 * (1 - s) * s * my + s * s * at[1]; pts.append((x, y))
    d.line(pts, fill=color, width=7, joint='curve')
    if u >= 1:
        (x1, y1), (x2, y2) = pts[-3], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1)
        for s in (2.5, -2.5): d.line([(x2, y2), (x2 - 26 * math.cos(ang + s / 5), y2 - 26 * math.sin(ang + s / 5))], fill=color, width=5)
    T = _txt(text_, HAND(size), color, 0, pad=14)
    if plate:   # white paper label behind the note so it reads over busy images
        Pl = Image.new('RGBA', T.size, (0, 0, 0, 0)); ImageDraw.Draw(Pl).rounded_rectangle([0, 6, T.width - 1, T.height - 6], radius=16, fill=(255, 255, 255, 235)); Pl.alpha_composite(T); T = shadow(Pl, (0, 6), 8, 110)
    put(im, T, frm[0], frm[1] - 30, u); return im

def shards(rgb, t, dur=.6, n=9, seed=4, box=None):
    """An image assembling from flying shards (or set t<0 for scattered). Returns RGBA layer the size of rgb."""
    h, w = rgb.shape[:2]; rnd = random.Random(seed); u = ease(t / dur); out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); src = Image.fromarray(rgb).convert('RGBA')
    pts = [(rnd.randrange(w), rnd.randrange(h)) for _ in range(n)]
    yy, xx = np.mgrid[0:h:4, 0:w:4]; dist = np.stack([(xx - x) ** 2 + (yy - y) ** 2 for x, y in pts]); lab = cv2.resize(dist.argmin(0).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
    for k, (x, y) in enumerate(pts):
        m = Image.fromarray(((lab == k) * 255).astype(np.uint8)); piece = src.copy(); piece.putalpha(m)
        dx, dy, rot = (x - w / 2) * 1.2 * (1 - u), (y - h / 2) * 1.2 * (1 - u) + 200 * (1 - u), (rnd.random() - .5) * 60 * (1 - u)
        if rot: piece = piece.rotate(rot, Image.BICUBIC, center=(x, y))
        out.alpha_composite(piece, (round(dx), round(dy)))
    return out

def ring_swoosh(im, center, r, t, color=RED2, width=34, dur=.35, start=-200):
    """Thick red ring drawn around the subject (bikul ZERO moment)."""
    u = ease(t / dur)
    if u > 0:
        d = ImageDraw.Draw(im); x, y = center; d.arc([x - r, y - r * .9, x + r, y + r * .9], start, start + 340 * u, fill=color, width=width)
    return im

def whip(im, u, horizontal=True):
    """Motion-blur whip transition: strongest at u=0.5. Use ~0.25 s centred on the cut."""
    k = int(90 * (1 - abs(2 * u - 1))) * 2 + 1
    if k < 5: return im
    a = np.asarray(im.convert('RGB')); ker = np.zeros((k, k), np.float32)
    if horizontal: ker[k // 2, :] = 1 / k
    else: ker[:, k // 2] = 1 / k
    return Image.fromarray(cv2.filter2D(a, -1, ker)).convert('RGBA')

def zoom_blur(im, u, strength=.12):
    """Radial zoom blur (punch-in transition)."""
    s = strength * (1 - abs(2 * u - 1))
    if s < .01: return im
    a = np.asarray(im.convert('RGB')).astype(np.float32); acc = np.zeros_like(a)
    for i in range(8):
        z = 1 + s * i / 7; acc += cv2.warpAffine(a, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray((acc / 8).astype(np.uint8)).convert('RGBA')

def clones(layer, n=3, spacing=None, scale=.62, t=0, stagger=.08):
    """n copies of a cut-out side by side (outer ones smaller/greyer) popping in one after another."""
    sp = spacing or round(layer.width * scale * .9); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for j, i in enumerate(order):
        u = ease((t - j * stagger) / .2)
        if u <= 0: continue
        s = scale * (1 if i == (n - 1) // 2 else .86) * (.7 + .3 * u); L = layer.resize((round(layer.width * s), round(layer.height * s)))
        put(out, L, W / 2 + (i - (n - 1) / 2) * sp, H / 2, u)
    return out

def search_bar(query, t, w=820, typed_dt=.06, placeholder='Search'):
    """Light UI search bar that types `query`, then a cursor clicks it (literalise 'search / open app')."""
    B = Image.new('RGBA', (w, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(B); d.rounded_rectangle([0, 0, w - 1, 149], radius=75, fill=(250, 250, 252), outline=(220, 220, 228), width=3)
    k = int(max(0, t) / typed_dt); s = query[:k]; f = font('poppins-medium', 50)
    d.text((110, 75), s if s else placeholder, font=f, fill=(30, 30, 40) if s else (160, 160, 170), anchor='lm')
    d.ellipse([38, 48, 82, 92], outline=(120, 120, 130), width=5); d.line([(76, 86), (92, 102)], fill=(120, 120, 130), width=6)
    if s and (t * 3) % 1 < .5 and k < len(query) + 6: x = 110 + f.getlength(s) + 6; d.line([(x, 45), (x, 105)], fill=RED2, width=4)
    return shadow(B, (0, 14), 20, 120)

def cursor(im, xy, t_click=None, t=0):
    """Arrow cursor with a click ripple at t_click."""
    x, y = xy; d = ImageDraw.Draw(im); poly = [(x, y), (x, y + 70), (x + 18, y + 54), (x + 32, y + 84), (x + 44, y + 78), (x + 30, y + 50), (x + 52, y + 48)]
    d.polygon(poly, fill=(20, 20, 26), outline=(255, 255, 255)); d.line(poly + [poly[0]], fill=(255, 255, 255), width=4)
    if t_click is not None and 0 <= t - t_click < .35:
        r = 20 + 90 * (t - t_click) / .35; a = int(200 * (1 - (t - t_click) / .35)); d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, a), width=6)
    return im

def card_stack(screens, t, h=900, angles=(-9, 8, 0), offsets=((-230, 40), (230, 40), (0, 0)), pills=None):
    """Tilted stack of rounded phone-screen cards (last one on top), fanning out; optional glowing pills under them."""
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, (sc, ang, (ox, oy)) in enumerate(zip(screens, angles, offsets)):
        u = ease((t - .08 * k) / .3)
        if u <= 0: continue
        s = Image.fromarray(sc); wd = round(h * s.width / s.height); s = rounded(s.resize((wd, h), Image.LANCZOS), 40)
        P = Image.new('RGBA', (wd + 20, h + 20), (0, 0, 0, 0)); ImageDraw.Draw(P).rounded_rectangle([0, 0, wd + 19, h + 19], radius=48, fill=(14, 14, 18)); P.alpha_composite(s, (10, 10))
        P = shadow(P, (0, 18), 24, 150).rotate(ang * u, Image.BICUBIC, expand=True); put(out, P, W / 2 + ox * u, H / 2 + 60 + oy * u)
    return out

def diamond_bg(c1=(40, 40, 44), c2=(14, 14, 16)):
    """Dark radial background with a fine diamond grid (the card-section backdrop)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H); g = np.clip(1 - r * 1.6, 0, 1)[..., None]
    a = np.array(c2, np.float32) * (1 - g) + np.array(c1, np.float32) * g
    grid = ((((xx + yy) % 70) < 2) | (((xx - yy) % 70) < 2)) & (r < .55); a[grid] += 14
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def logo_reveal(t, line_parts=None):
    """Glowing app icon + name on black (the course-logo reveal)."""
    from kit import ICON, rounded as _r, CFG
    im = Image.new('RGBA', (W, H), (6, 6, 8, 255)); u = ease(t / .35)
    ic = _r(ICON.resize((320, 320), Image.LANCZOS), 76); g = glow(ic, (120, 170, 255), 40, .7)
    put(im, pop_in(g, t, .35, .6, 10), 540, 720)
    if t > .2: put(im, pop_in(glow(_txt(CFG['app_name'], font('clash-bold', 120), Wh, 0), (120, 170, 255), 26, .5), t - .2, .3), 540, 1000)
    return im
