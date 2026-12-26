"""Show a screen recording on a real hand-held phone (stock POV clip with a green screen).

    from phone import PhoneComposite
    ph = PhoneComposite(background_rgb)          # 1080x1920 RGB shown behind the hand (e.g. blurred desk/notebook)
    frame = ph.frame(q, screen_rgb, flash=0)     # q = seconds since the phone shot started; returns RGB uint8

The clip is 247 frames (8.2 s at 30 fps); longer shots ping-pong. Masks (hand+phone alpha, screen mask,
screen corners) are precomputed in assets/phone/cache. Frames of the clip are extracted on first use.
The hand clip is from Pexels (free licence): pexels.com/video/12039562
"""
import os, glob, numpy as np, cv2
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET = os.path.join(HERE, 'assets', 'phone')
FR = os.path.join(HERE, '.cache', 'phone_frames')
N = 247

def _frames():
    if len(glob.glob(f'{FR}/*.jpg')) < N:
        os.makedirs(FR, exist_ok=True)
        os.system(f'ffmpeg -v error -y -i "{ASSET}/hand_greenscreen.mp4" -vf fps=30 -q:v 2 "{FR}/%04d.jpg"')

def pingpong(k, n=N): k %= 2 * n - 2; return 1 + (k if k < n else 2 * n - 2 - k)

class PhoneComposite:
    def __init__(self, background_rgb, warm=(1.0, .95, .86), gain=.92):
        _frames(); self.bg = background_rgb.astype(np.float32); self.warm = np.array(warm, np.float32) * gain
    def frame(self, q, screen_rgb, flash=0.0):
        i = pingpong(int(q * 30)); d = np.load(f'{ASSET}/cache/{i:04d}.npz')
        A = d['A'][..., None] / 255.; S = d['S'][..., None] / 255.; Q = d['Q'].astype(np.float32)
        hand = cv2.cvtColor(cv2.imread(f'{FR}/{i:04d}.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) * self.warm   # warm to match indoor light
        hand[..., 1] = np.minimum(hand[..., 1], np.maximum(hand[..., 0], hand[..., 2]) * 1.05)                  # remove green spill
        out = self.bg * (1 - A) + hand * A
        c = screen_rgb.astype(np.float32); h, w = c.shape[:2]
        P = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), Q)
        cw = cv2.warpPerspective(c, P, (1080, 1920), flags=cv2.INTER_LINEAR)
        if flash > 0: cw = cw + (255 - cw) * flash          # camera-shutter flash on the screen
        return np.clip(out * (1 - S) + cw * S, 0, 255).astype(np.uint8)
