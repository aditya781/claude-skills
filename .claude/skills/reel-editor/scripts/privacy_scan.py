"""Find private moments in a phone screen recording (photo gallery / picker, notification shade, chats).

    python privacy_scan.py <recording.mp4> <out_dir> [--step 0.5]

1. Writes timestamped contact sheets (<out_dir>/scan_N.jpg) — LOOK at them with the Read tool; a human eye
   is the real check. Gallery grids of personal photos are easy to spot.
2. Prints a hint list of time ranges whose look changes sharply (gallery sheets sliding in, shade pulled down).
Then write the excluded ranges down (e.g. EXCLUDE = [(5.2, 8.0), (33.7, 36.0)]) and, after building the
timeline, assert that no used source time falls inside them — include ~0.3 s either side for slide animations.
"""
import sys, os, glob, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
def main():
    src, out = sys.argv[1], sys.argv[2]; step = float(sys.argv[sys.argv.index('--step') + 1]) if '--step' in sys.argv else .5
    os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'fps={1/step},scale=200:-2', f'{tmp}/%05d.jpg'])
    fs = sorted(glob.glob(f'{tmp}/*.jpg')); fnt = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 22)
    W, H = Image.open(fs[0]).size; W, H = 100, round(100 * H / W); c, per = 20, 80
    for n in range(0, len(fs), per):
        grp = fs[n:n + per]; S = Image.new('RGB', (W * c, (H + 26) * ((len(grp) + c - 1) // c)))
        for k, f in enumerate(grp):
            x, y = (k % c) * W, (k // c) * (H + 26); S.paste(Image.open(f).resize((W, H)), (x, y)); ImageDraw.Draw(S).text((x + 4, y + H + 2), f'{(n+k)*step:.1f}', font=fnt, fill='white')
        S.save(f'{out}/scan_{n//per+1}.jpg'); print('wrote', f'{out}/scan_{n//per+1}.jpg')
    # hint: colourful photo grids differ strongly from the app's dark UI
    feats = []
    for f in fs:
        a = np.asarray(Image.open(f).convert('RGB').resize((40, 88))).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
        feats.append((np.hypot((r - g).std(), (.5 * (r + g) - b).std()), a.mean()))
    col = np.array([x[0] for x in feats]); thr = np.median(col) + 2.5 * (np.median(np.abs(col - np.median(col))) + 1)
    flag = col > thr; rng = []; s = None
    for k, v in enumerate(list(flag) + [False]):
        if v and s is None: s = k
        if not v and s is not None: rng.append((round(s * step - .3, 1), round(k * step + .3, 1))); s = None
    print('hint (check these on the sheets, the metric is rough):', rng or 'none flagged')
if __name__ == '__main__': main()
