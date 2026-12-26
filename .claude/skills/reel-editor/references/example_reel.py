"""Minimal complete reel: hook clip -> app on a hand-held phone -> result -> end card.

Copy to <work>/reel.py, then:
    <skill>/.venv/bin/python <skill>/scripts/render.py preview <work>/reel.py 0.5 3 6 9.5
    <skill>/.venv/bin/python <skill>/scripts/render.py render  <work>/reel.py <work>/mix.wav ~/Downloads/<name>.mp4
Frames for clips come from kit.extract_frames(video, folder) — run once, it caches to the folder.
"""
import os, sys
SKILL = os.path.expanduser('~/Desktop/personal-projects/claude-skills/.claude/skills/reel-editor')
sys.path.insert(0, f'{SKILL}/scripts')
from kit import *                      # W, H, FPS, YEL, INK, Wh, Clip, cover, zoom, topshade, to_im, caption, pill, put, punch, apply_punch, end_card ...
from phone import PhoneComposite
import cv2, numpy as np

TOT = 12.0                             # seconds
HOOK = Clip('frames/finished')         # frames extracted earlier with extract_frames('finished.mp4', 'frames/finished')
REC = Clip('frames/recording')         # the screen recording, extracted at its own size: extract_frames(p, 'frames/recording', 720, 1584)
EXCLUDE = [(5.2, 8.0)]                 # private ranges from privacy_scan.py (seconds of the recording)
BG = cv2.GaussianBlur(cover(rd('photos/desk.jpg')), (0, 0), 7) * np.float32(.8)
PH = PhoneComposite(BG)

CAPS = [(0.0, [('Ye', Wh), ('maine', Wh), ('banaya', Wh), ('😳', 0)]),
        (3.0, [('GRIDSKETCH', YEL), ('kholo', Wh)]),
        (6.0, [('Photo', Wh), ('pe', Wh), ('GRID', YEL), ('lagao', Wh), ('✨', 0)]),
        (9.5, None)]                   # None = no caption (end card)
APPMAP = [(3.0, 6.0, 1.5, 4.5), (6.0, 9.5, 38.0, 42.0)]   # (reel t0, t1, recording s0, s1)
CUTS = [3.0, 9.5]

def rec_time(t):
    for a, b, s0, s1 in APPMAP:
        if a <= t < b: return s0 + (s1 - s0) * (t - a) / (b - a)
    return APPMAP[-1][3]
assert not any(lo <= rec_time(i / FPS) < hi for i in range(int(3 * FPS), int(9.5 * FPS)) for lo, hi in EXCLUDE), 'private frame used'

def frame(i):
    t = i / FPS
    if t >= 9.5: return end_card([('Grid', YEL), ('se', Wh), ('draw', Wh), ('karo', Wh), ('✏', 0)], t - 9.5).convert('RGB')
    if t < 3.0:
        im = to_im(topshade(zoom(HOOK.at(t * .6), 1 + .1 * t / 3)))
    else:
        im = to_im(topshade(PH.frame(t - 3.0, REC.at(rec_time(t))), 520, 150))
        put(im, pill('STEP 1' if t < 6 else 'STEP 2'), W / 2, 215)
    im = apply_punch(im, punch(t, CUTS))
    caption(im, t, CAPS)
    return im.convert('RGB')

# Sound, in a separate small script (mix.py):
#   from audio import Mix
#   mx = Mix(12.0); mx.music(os.path.expanduser('~/Desktop/personal-projects/claude-skills/.claude/skills/reel-editor/assets/music/doodle-ref-r2-bed.mp3'), db=-19, dips=[(9.1, 9.5, .4)])
#   mx.sfx('whoosh', [3.0, 9.5], db=-26, lead=.22); mx.sfx('pop', [0.0, 3.0, 6.0], db=-33); mx.sfx('boom', [0.0], db=-18)
#   mx.save('mix.wav')
