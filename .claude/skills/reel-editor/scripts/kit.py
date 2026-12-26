"""Shared building blocks for 1080x1920 reels.

Import from a reel script:
    import sys; sys.path.insert(0, '<skill>/scripts'); from kit import *

Everything works on PIL RGBA images (overlays) and NumPy RGB arrays (footage).
"""
import os, glob, functools
import numpy as np, cv2, yaml
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = yaml.safe_load(open(os.environ.get('REEL_CONFIG', os.path.join(SKILL, 'config.yaml'))))
W, H, FPS = 1080, 1920, 30
# ---------- Instagram safe zones (measured from framing-guide reels; ±20 px) ----------
SAFE_X0, SAFE_X1 = 150, 930      # side margins (edge crop)
SAFE_TOP = 220                   # IG top bar / "Reels" header above this
SAFE_BOTTOM = 1500               # logos, CTAs, banners stay above this (caption/username/audio cover the rest)
CAPTION_MAX_Y = 1600             # absolute lowest for any text
BUTTONS = (930, 900)             # like/comment/share column: x > 930 and y > 900 is unsafe
LAYOUT = dict(                   # talking-head template (v08/v09): centre x = 540
    headline=(285, 225, 790, 515),   # hook text / logo / profile card, above the head
    eye_y=670,                       # put the eyes here (~35% of height), not at 22% (too close)
    caption_y=1090,                  # spoken captions just under the chin (55–59%)
    broll=(285, 1160, 790, 1480),    # phone composite / screenshot cut-ins over the torso
)
YEL = tuple(CFG['colors']['yellow']); INK = tuple(CFG['colors']['ink']); RED = tuple(CFG['colors']['red']); Wh = (255, 255, 255)

def _font(spec, size):
    if isinstance(spec, list): return ImageFont.truetype(spec[0], size, index=spec[1])
    return ImageFont.truetype(spec, size)
def F(size, kind='brand'): return _font(CFG['fonts'][kind], size)

# Bundled fonts (assets/fonts; Google Fonts OFL + Clash Display ITF FFL). Picked from the "12 best fonts for hooks" reel.
FONTDIR = os.path.join(SKILL, 'assets', 'fonts')
FONTS = {   # family: (file, default weight for variable fonts or None)
    'clash': ('ClashDisplay-Semibold.otf', None), 'clash-bold': ('ClashDisplay-Bold.otf', None),       # hooks
    'archivo': ('Archivo.ttf', 'ExtraBold'), 'archivo-black': ('ArchivoBlack-Regular.ttf', None),        # hooks, heavy wide
    'anton': ('Anton-Regular.ttf', None), 'bebas': ('BebasNeue-Regular.ttf', None),                      # condensed caps keywords
    'gabarito': ('Gabarito.ttf', 'Bold'), 'inter': ('Inter.ttf', 'SemiBold'), 'instrument': ('InstrumentSans.ttf', 'SemiBold'),  # captions
    'montserrat': ('Montserrat.ttf', 'ExtraBold'), 'poppins': ('Poppins-Bold.ttf', None), 'poppins-black': ('Poppins-Black.ttf', None),
    'poppins-medium': ('Poppins-Medium.ttf', None), 'outfit': ('Outfit.ttf', 'ExtraBold'),
    'playfair': ('PlayfairDisplay.ttf', 'Bold'), 'playfair-italic': ('PlayfairDisplay-Italic.ttf', 'Bold Italic'),   # elegant / helper words
    'serif-italic': ('InstrumentSerif-Italic.ttf', None), 'serif': ('InstrumentSerif-Regular.ttf', None),
}
@functools.lru_cache(None)
def font(family, size, weight=None):
    """font('anton', 160) · font('montserrat', 60, 'Black') · font('playfair-italic', 44). Never Papyrus/Arial/Comic Sans."""
    fn, w = FONTS[family]; f = ImageFont.truetype(os.path.join(FONTDIR, fn), size)
    if weight or w:
        try: f.set_variation_by_name(weight or w)
        except Exception: pass
    return f

def safe_overlay(im):
    """Preview helper: tint the unsafe areas red (like the framing-guide reels) to check placement. Never render it."""
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(o); red = (255, 40, 40, 70)
    d.rectangle([0, 0, W, SAFE_TOP], fill=red); d.rectangle([0, SAFE_BOTTOM, W, H], fill=red)
    d.rectangle([0, SAFE_TOP, SAFE_X0, SAFE_BOTTOM], fill=red); d.rectangle([SAFE_X1, SAFE_TOP, W, SAFE_BOTTOM], fill=(255, 40, 40, 35))
    d.rectangle([BUTTONS[0], BUTTONS[1], W, SAFE_BOTTOM], fill=red)
    out = im.convert('RGBA').copy(); out.alpha_composite(o); return out

ease = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
cl = lambda u: min(max(u, 0), 1)
lerp = lambda a, b, u: a + (b - a) * u

# ---------- footage helpers (NumPy RGB) ----------
def rd(path): return cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
def cover(img, w=W, h=H, fy=.5):
    """Scale to fill w x h and crop; fy picks the vertical crop position (0 top, 1 bottom)."""
    s = max(w / img.shape[1], h / img.shape[0]); r = cv2.resize(img, (round(img.shape[1] * s), round(img.shape[0] * s)), interpolation=cv2.INTER_AREA)
    y = int((r.shape[0] - h) * fy); x = (r.shape[1] - w) // 2; return r[y:y + h, x:x + w]
def zoom(a, z, cx=W / 2, cy=H / 2):
    """Camera move: view centred on (cx, cy) at zoom z."""
    M = np.array([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]], np.float32)
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def topshade(a, h=620, s=170):
    """Darken the top so captions read on bright footage."""
    g = np.linspace(s, 0, h)[:, None, None] / 255.; a = a.astype(np.float32); a[:h] *= 1 - g; return a.astype(np.uint8)
def to_im(a): return Image.fromarray(a).convert('RGBA')

class Clip:
    """Frames extracted with extract_frames(); clip(t, t0, s0, speed) maps reel time to a source frame."""
    def __init__(self, folder): self.d = folder; self.n = len(glob.glob(f'{folder}/*.jpg'))
    def at(self, src_t): i = min(self.n, max(1, 1 + int(src_t * FPS))); return rd(f'{self.d}/{i:04d}.jpg')
    def __call__(self, t, t0, s0, speed=1.0): return self.at(s0 + (t - t0) * speed)

def extract_frames(video, out_dir, w=W, h=H):
    """ffmpeg auto-rotates phone clips; frames are cover-cropped to w x h at 30 fps."""
    os.makedirs(out_dir, exist_ok=True)
    os.system(f'ffmpeg -v error -y -i "{video}" -vf "scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}" -q:v 3 "{out_dir}/%04d.jpg"')
    return Clip(out_dir)

# ---------- overlays (PIL RGBA) ----------
@functools.lru_cache(None)
def emoji(c, z):
    f = ImageFont.truetype(CFG['fonts']['emoji'], 160); im = Image.new('RGBA', (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20, 20), c, font=f, embedded_color=True); return im.crop(im.getbbox()).resize((z, z), Image.LANCZOS)

def text(parts, size, maxw=980, sw=8, kind='brand'):
    """Caption line from [(word, colour), ...]; colour 0 means the word is an emoji. Shrinks to fit maxw.
    Note: use '✏' without the FE0F variation selector (raqm crashes on it)."""
    while True:
        f = F(size, kind); sp = size * .27; ws = [f.getlength(w) if c else size * 1.05 for w, c in parts]; tw = sum(ws) + sp * (len(ws) - 1)
        if tw <= maxw or size < 30: break
        size -= 2
    im = Image.new('RGBA', (round(tw) + 60, round(size * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30; y = size * .85
    for (w, c), l in zip(parts, ws):
        if c: d.text((x, y), w, font=f, fill=c, anchor='lm', stroke_width=sw, stroke_fill=(8, 8, 12))
        else: im.alpha_composite(emoji(w, round(size)), (round(x), round(y - size * .5)))
        x += l + sp
    return im

def put(base, s, cx, cy, a=1):
    """Paste s centred at (cx, cy) with opacity a."""
    if a <= 0: return
    if a < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(s, (round(cx - s.width / 2), round(cy - s.height / 2)))

def pill(txt, bg=YEL, fg=INK, size=46):
    """Rounded label, e.g. pill('STEP 1'). A trailing emoji is drawn in colour."""
    f = F(size); em = None
    if ord(txt[-1]) > 0x2600: em = txt[-1]; txt = txt[:-1].rstrip()
    w = f.getlength(txt) + 70 + (size * 1.3 if em else 0); s = Image.new('RGBA', (round(w), round(size * 1.75)), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle([0, 0, s.width - 1, s.height - 1], radius=22, fill=bg); d.text((35, s.height / 2), txt, font=f, fill=fg, anchor='lm')
    if em: s.alpha_composite(emoji(em, round(size * 1.05)), (round(w - 35 - size * 1.05), round(s.height / 2 - size * .53)))
    return s

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=r, fill=255); im = im.convert('RGBA'); im.putalpha(m); return im

ICON = Image.open(os.path.expanduser(CFG['icon'])).convert('RGB')

# ---------- captions & motion ----------
def caption(im, t, caps, y=330, size=80):
    """caps = [(start_time, parts or None), ...] sorted by time; shows the latest one with a quick pop-in."""
    k = [c for c in caps if c[0] <= t]
    if not k or not k[-1][1]: return
    s0, parts = k[-1]; s = text(parts, size); z = .86 + .14 * ease((t - s0) / .12)
    if z < 1: s = s.resize((round(s.width * z), round(s.height * z)), Image.BILINEAR)
    put(im, s, W / 2, y)

def punch(t, times, amount=.06, dur=.28):
    """Zoom factor for a quick 'punch-in' on each cut/key moment."""
    z = 1.0
    for p in times:
        if 0 <= t - p < dur: z = max(z, 1 + amount * (1 - ease((t - p) / dur)))
    return z
def apply_punch(im, z):
    return im if z <= 1 else to_im(zoom(np.asarray(im.convert('RGB')), z))

# ---------- brand pieces ----------
def gradient_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a, b = CFG['colors']['purple_top'], CFG['colors']['purple_bottom']
    g = np.stack([np.interp(yy, [0, H], [a[i], b[i]]) for i in range(3)], -1); g[((xx % 90) < 2) | ((yy % 90) < 2)] += 16
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
_BG = None
def end_card(line_parts, t_since=1.0):
    """Logo, app name, a one-line hook, privacy line, CTA pill. line_parts like [('Doodle', YEL), ('grid', YEL), ('se', Wh), ('draw', Wh), ('karo', Wh), ('✏', 0)]."""
    global _BG
    if _BG is None: _BG = gradient_bg()
    im = _BG.copy(); d = ImageDraw.Draw(im); d.rounded_rectangle([363, 373, 717, 727], radius=90, fill='white')
    im.alpha_composite(rounded(ICON.resize((330, 330), Image.LANCZOS), 78), (375, 385))
    d.text((540, 830), CFG['app_name'], font=F(124), fill=Wh, anchor='mm'); put(im, text(line_parts, 74, 940, 0), 540, 955)
    d.text((540, 1050), CFG['privacy_line'], font=F(36, 'brand_semibold'), fill=(222, 218, 255), anchor='mm'); put(im, pill(CFG['cta'], YEL, INK, 56), 540, 1190)
    if t_since < .2: im = Image.blend(im, Image.new('RGBA', im.size, 'white'), .6 * (1 - t_since / .2))
    return im

def banner(width=960):
    """White app banner: icon, name, tagline, yellow 'Check bio' button (meme reels)."""
    B = Image.new('RGBA', (width, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(B); d.rounded_rectangle([0, 0, width - 1, 139], radius=36, fill='white')
    B.alpha_composite(rounded(ICON.resize((104, 104), Image.LANCZOS), 26), (18, 18))
    d.text((140, 52), CFG['app_name'], font=F(50), fill=INK, anchor='lm'); d.text((141, 100), f"{CFG['tagline']} • No ads", font=F(26, 'brand_semibold'), fill=(105, 100, 130), anchor='lm')
    p = pill('Check bio 👆', YEL, INK, 34); B.alpha_composite(p, (width - p.width - 24, (140 - p.height) // 2)); return B

def appcard(img_rgb, h):
    """A phone screenshot as a small rounded card (picture-in-picture)."""
    s = Image.fromarray(img_rgb); w = round(h * s.width / s.height); s = s.resize((w, h), Image.LANCZOS)
    p = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); ImageDraw.Draw(p).rounded_rectangle([0, 0, w + 15, h + 15], radius=30, fill=(14, 14, 18), outline=(255, 255, 255), width=4)
    p.alpha_composite(rounded(s, 24), (8, 8)); return p

def contact_sheet(images, labels=None, cols=8, w=270):
    ims = [i.convert('RGB').resize((w, round(w * i.height / i.width))) for i in images]; h = max(i.height for i in ims)
    S = Image.new('RGB', (w * cols, (h + 28) * ((len(ims) + cols - 1) // cols)), (0, 0, 0)); d = ImageDraw.Draw(S)
    for k, i in enumerate(ims):
        x, y = (k % cols) * w, (k // cols) * (h + 28); S.paste(i, (x, y))
        if labels: d.text((x + 6, y + h + 4), str(labels[k]), font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20), fill='white')
    return S
