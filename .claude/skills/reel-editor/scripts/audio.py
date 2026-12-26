"""Sound design: music bed (optionally ducked under a voice) + synthesized SFX, mixed to one WAV.

    from audio import Mix
    mx = Mix(total_seconds)
    mx.music('music.wav', db=-19, start=0.0)            # no voice: music around -19 dB RMS
    mx.voice('vo.wav')                                   # with voice: then call mx.music(..., duck=True) -> -29 dB under speech, -22 dB in gaps
    mx.sfx('whoosh', [2.4, 3.6], db=-26, lead=.22)       # whoosh starts slightly before each cut
    mx.sfx('pop', caption_times, db=-33)
    mx.scratch(3.7, 6.5)                                 # pencil/charcoal scratching under drawing footage
    mx.save('mix.wav')
    mx.anim('random_rise', 4.0)                          # paired sound for an fx.animate() text animation (same start time)
    mx.reveal(25.4)                                      # riser -> 0.25 s silence -> boom + bell on the reveal frame
Sounds: the REAL ones cut from the reference reels live in assets/sfx/<category>/<name>.wav (96 files, index.json
lists source reel + timestamps) — use any as 'category/name', e.g. mx.sfx('meme/vine_boom', [3.2]). Common aliases
(whoosh, pop, click, boom, riser, shutter, glitch, coin, level_up, womp, vine_boom, faah, bruh …) point at them; the
old synthesized versions remain as 'synth_<name>' and as fallbacks (bell, hiss, tick, beep have no real version).
The user has the rights to these reference sounds. music_previews/ are ~3 s song previews for choosing a track;
use a full track only when the user supplies the file.
Music from a reference reel: see music.py.
"""
import numpy as np, soundfile as sf, subprocess, os, tempfile
from scipy.signal import butter, sosfilt
R = 44100
import glob
SFX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sfx')
ALIASES = {   # common name -> real file from the reference reels
    'whoosh': 'transition/woosh_1', 'whoosh2': 'transition/woosh_2', 'deep_whoosh': 'transition/deep_woosh',
    'film_burn': 'transition/film_burn', 'reverse': 'transition/reverse_playback', 'shutter': 'transition/camera_shutter',
    'whipcut': 'motion/whipcut', 'pop': 'cartoon/pop', 'click': 'ui/mouse_click', 'toggle': 'ui/toggle',
    'notification': 'ui/notification', 'glitch': 'ui/glitch', 'typing': 'ui/keyboard_typing', 'loading': 'ui/digital_loading',
    'counter': 'ui/glitchy_counter', 'squeak': 'textanim/rubber_squeak', 'beeps': 'textanim/pi_pi_beeps',
    'mechanical': 'textanim/mechanical_noise', 'boom': 'cinematic/boom', 'hit': 'cinematic/hit', 'downer': 'cinematic/downer',
    'riser': 'viral/riser', 'metallic_rise': 'cinematic/metallic_rise', 'ascent': 'motion/ascent', 'pressure': 'motion/pressure',
    'heartbeat': 'cinematic/heartbeat', 'impact': 'motion/vault', 'fracture': 'motion/fracture', 'capture': 'motion/capture',
    'datastream': 'motion/datastream', 'coin': 'gaming/coin_collect', 'level_up': 'gaming/level_up',
    'level_complete': 'gaming/level_complete', 'power_up': 'gaming/power_up', 'womp': 'cartoon/womp_womp',
    'boing': 'cartoon/boing', 'punch': 'cartoon/punch', 'slide_whistle': 'cartoon/slide_whistle',
    'vine_boom': 'viral/vine_boom', 'core': 'viral/core', 'faah': 'viral/faah', 'reveal_sting': 'viral/among_us_reveal',
    'bruh': 'meme/bruh', 'huh': 'meme/huh', 'oof': 'meme/roblox_oof', 'bonk': 'meme/bonk', 'brush': 'action/brushing',
}
def _rms(a): return np.sqrt((a ** 2).mean()) + 1e-9
def _load(path):
    if not path.lower().endswith('.wav'):
        t = tempfile.mktemp(suffix='.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '2', '-ar', str(R), t], check=True); path = t
    a, r = sf.read(path)
    if a.ndim == 1: a = np.stack([a, a], 1)
    return a
class Mix:
    def __init__(self, total):
        self.n = int(total * R); self.out = np.zeros((self.n, 2)); self.V = None; self.rng = np.random.default_rng(0)
        tt = lambda d: np.arange(int(d * R)) / R; self.tt = tt; bp = lambda lo, hi: butter(2, [lo, hi], 'bandpass', fs=R, output='sos')
        click = self.rng.normal(0, 1, int(.05 * R)) * np.exp(-tt(.05) / .008)
        self.lib = {
            'pop': np.sin(2 * np.pi * (900 + 700 * tt(.1) / .1) * tt(.1)) * np.exp(-tt(.1) / .025),
            'bell': sum(np.sin(2 * np.pi * f * tt(1.2)) * np.exp(-tt(1.2) * k) for f, k in [(1318, 3), (1976, 5), (2637, 7), (3136, 9)]),
            'boom': np.sin(2 * np.pi * (70 - 25 * tt(.7) / .7) * tt(.7)) * np.exp(-tt(.7) / .2),
            'riser': sosfilt(bp(1200, 8000), self.rng.normal(0, 1, int(.8 * R))) * np.linspace(0, 1, int(.8 * R)) ** 2.5,
            'shutter': np.concatenate([click, np.zeros(int(.07 * R)), click * .8]),
            'tick': np.sin(2 * np.pi * 3000 * tt(.02)) * np.exp(-tt(.02) / .004),
            'hiss': sosfilt(bp(3000, 10000), self.rng.normal(0, 1, int(1.2 * R))) * np.minimum(1, np.minimum(tt(1.2) / .05, (1.2 - tt(1.2)) / .3)),
        }
        w = sosfilt(bp(600, 5000), self.rng.normal(0, 1, int(.4 * R))); self.lib['whoosh'] = w * np.sin(np.linspace(0, np.pi, len(w))) ** 2
        n = self.rng.normal
        # --- added from the SFX guides (text-animation pairs + "Sound effects 101") ---
        self.lib['click'] = np.sin(2 * np.pi * 1900 * tt(.04)) * np.exp(-tt(.04) / .008) + .5 * n(0, 1, int(.04 * R)) * np.exp(-tt(.04) / .004)
        self.lib['tick'] = np.sin(2 * np.pi * 1300 * tt(.03)) * np.exp(-tt(.03) / .005) + .3 * n(0, 1, int(.03 * R)) * np.exp(-tt(.03) / .002)
        self.lib['beep'] = np.sign(np.sin(2 * np.pi * 3400 * tt(.025))) * .6 * np.minimum(1, (.025 - tt(.025)) / .005)
        g = n(0, 1, int(.5 * R)); gate = np.repeat(self.rng.random(int(.5 * R) // 900 + 1) > .45, 900)[:len(g)]
        self.lib['glitch'] = (sosfilt(butter(2, 2000, 'highpass', fs=R, output='sos'), g) * .6 + np.sin(2 * np.pi * 75 * tt(.5))) * gate * np.round(np.sin(2 * np.pi * 75 * tt(.5)) * 4) / 4
        sq = sosfilt(bp(1500, 5000), n(0, 1, int(.5 * R))) * (.6 + .4 * np.sin(2 * np.pi * 45 * tt(.5)))
        self.lib['squeak'] = sq * np.sin(np.linspace(0, np.pi, len(sq))) + .3 * np.sin(2 * np.pi * (900 + 1400 * tt(.5)) * tt(.5)) * np.exp(-tt(.5) * 3)
        dw = n(0, 1, int(.8 * R)); dw = np.cumsum(dw); dw -= np.convolve(dw, np.ones(200) / 200, 'same')   # pinkish
        env = np.minimum(tt(.8) / .4, (.8 - tt(.8)) / .4); lp = np.concatenate([sosfilt(butter(2, f, 'lowpass', fs=R, output='sos'), dw[i:i + 2205]) for i, f in zip(range(0, len(dw), 2205), np.interp(np.arange(0, len(dw), 2205), [0, len(dw) * .5, len(dw)], [200, 1500, 300]))])[:len(dw)]
        self.lib['deep_whoosh'] = lp * env + .4 * np.sin(2 * np.pi * (50 + 30 * tt(.8) / .8) * tt(.8)) * env
        mech = n(0, 1, int(1.2 * R)) * np.repeat(self.rng.random(int(1.2 * R) // 1500 + 1), 1500)[:int(1.2 * R)]
        self.lib['mechanical'] = mech * (.5 + .5 * np.sign(np.sin(2 * np.pi * 50 * tt(1.2)))) * np.minimum(1, (1.2 - tt(1.2)) / .2)
        sq2 = lambda f0, f1, d: np.sign(np.sin(2 * np.pi * np.interp(tt(d), [0, d], [f0, f1]) * tt(d))) * .5 * np.exp(-tt(d) * 6)
        self.lib['coin'] = np.concatenate([sq2(988, 988, .07), sq2(1319, 1319, .25)])
        self.lib['level_up'] = np.concatenate([sq2(f, f, .09) for f in (523, 659, 784, 1047)] + [sq2(1319, 1319, .3)])
        womp = lambda f: np.sign(np.sin(2 * np.pi * np.interp(tt(.45), [0, .45], [f, f * .9]) * tt(.45))) * .4 * np.minimum(1, (.45 - tt(.45)) / .1)
        self.lib['womp'] = np.concatenate([womp(392), womp(370), womp(349), np.concatenate([womp(330), womp(311)])])
        hb = lambda: np.sin(2 * np.pi * 55 * tt(.12)) * np.exp(-tt(.12) / .04)
        self.lib['heartbeat'] = np.concatenate([hb(), np.zeros(int(.12 * R)), hb() * .7, np.zeros(int(.5 * R))])
        self.lib['film_burn'] = sosfilt(bp(300, 3000), n(0, 1, int(.7 * R))) * np.minimum(tt(.7) / .25, (.7 - tt(.7)) / .45) ** 2
        # --- REAL sounds cut from the reference reels (assets/sfx, see index.json) take priority over the synthesized ones.
        # Any file is addressable as 'category/name' (e.g. 'meme/vine_boom'); the common names below are aliases.
        self.real = {}
        for p in glob.glob(os.path.join(SFX, '*', '*.wav')):
            if '/music_previews/' in p: continue
            a, r = sf.read(p); self.real[os.path.relpath(p, SFX)[:-4]] = a if a.ndim == 2 else np.stack([a, a], 1)
        for k in list(self.lib): self.lib['synth_' + k] = self.lib[k]
        for alias, key in ALIASES.items():
            if key in self.real: self.lib[alias] = self.real[key]
        self.lib.update(self.real)
    def add(self, a, t, db):
        if a.ndim == 1: a = np.stack([a, a], 1)
        a = a / _rms(a) * 10 ** (db / 20); i = int(t * R)
        if i >= self.n: return
        a = a[:self.n - i]; self.out[i:i + len(a)] += a
    def sfx(self, name, times, db=-30, lead=0.0):
        for t in times: self.add(self.lib[name], max(0, t - lead), db)
    def voice(self, path, presence=True):
        v = _load(path).mean(1); V = np.zeros(self.n); V[:min(len(v), self.n)] = v[:self.n]
        if presence: V = V + .25 * sosfilt(butter(2, 3000, 'highpass', fs=R, output='sos'), V)
        self.V = V; self.out += np.stack([V, V], 1)
    def music(self, path, db=-19, start=0.0, duck=False, fade_out=1.0, dips=()):
        """dips: [(t0, t1, gain)] e.g. a short drop before a reveal."""
        m = _load(path)[int(start * R):]
        while len(m) < self.n: m = np.concatenate([m, m])
        m = m[:self.n] / _rms(m[:self.n]); g = np.full(self.n, 10 ** (db / 20))
        if duck and self.V is not None:
            h = int(.02 * R); ve = np.array([np.sqrt((self.V[i:i + h] ** 2).mean()) for i in range(0, self.n, h)])
            act = np.convolve((ve > 10 ** (-38 / 20)).astype(float), np.ones(15) / 15, 'same'); g = np.interp(np.arange(self.n), np.arange(len(act)) * h, 10 ** ((-29 * act - 22 * (1 - act)) / 20))
        f = int(.3 * R); g[:f] *= np.linspace(0, 1, f); f = int(fade_out * R); g[-f:] *= np.linspace(1, 0, f)
        for t0, t1, k in dips: g[int(t0 * R):int(t1 * R)] *= k
        self.out += m * g[:, None]
    def scratch(self, a, b, db=-31):
        L = int((b - a) * R); nz = sosfilt(butter(2, [2500, 7000], 'bandpass', fs=R, output='sos'), self.rng.normal(0, 1, L)); t = self.tt(b - a)
        am = np.clip(np.sin(2 * np.pi * 6 * t + np.sin(2 * np.pi * .9 * t) * 3), 0, 1) ** 1.5; am = np.convolve(am, np.ones(400) / 400, 'same'); self.add(nz * am, a, db)
    # ---- event helpers (pairing rules from the SFX guides) ----
    def anim(self, kind, t0, text='', db=None):
        """Sound for a fx.animate() text animation starting at t0 — texture matches motion, starts on the same frame."""
        from fx import ANIM_SFX, ANIM_DUR, anim_events
        snd = ANIM_SFX[kind]; ev = anim_events(kind, t0, text)
        real = {'typing': 'textanim/keyboard_typing', 'ticks': 'textanim/scroll_ticks', 'beeps': 'textanim/pi_pi_beeps',
                'shutter_burst': 'textanim/shutter_burst', 'glitch': 'textanim/glitch', 'squeak': 'textanim/rubber_squeak',
                'mechanical': 'textanim/mechanical_noise', 'deep_whoosh': 'textanim/deep_woosh'}.get(snd)
        if real in self.real:   # the exact sound the reference reel paired with this animation, cut to the motion length
            a = self.real[real]; L = int(max(ANIM_DUR[kind] + .15, .3) * R)
            if len(a) > L: a = a[:L].copy(); f = int(.05 * R); a[-f:] *= np.linspace(1, 0, f)[:, None]
            self.add(a, t0, db or -27); return
        if snd == 'typing':
            for i, t in enumerate(ev): self.add(self.lib['click'] * (1 + .1 * self.rng.normal()), t, (db or -30) - 2 * (i % 2))
        elif snd == 'ticks':
            for t in ev: self.add(self.lib['tick'], t, db or -31)
        elif snd == 'beeps':
            for k in range(8): self.add(self.lib['beep'], t0 + k * .05, db or -34)
        elif snd == 'shutter_burst':
            for t in ev: self.add(self.lib['shutter'], t, db or -30)
        else: self.add(self.lib[snd], t0, db or {'boom': -18, 'pop': -30}.get(snd, -28))
    def cuts(self, times, kind='whoosh', db=-26):
        """Whoosh peaks ON the cut, so it starts ~0.2 s early."""
        self.sfx(kind, times, db, lead=.22 if kind == 'whoosh' else .3)
    def reveal(self, t, riser=1.2, gap=.25, db=-18):
        """Riser ending `gap` s before t, a beat of silence (music dipped), then boom + bell on the reveal frame."""
        r = self.lib['metallic_rise'] if riser > 1.0 and 'metallic_rise' in self.lib else self.lib['riser']   # real risers from the reels
        self.add(r, max(0, t - gap - len(r) / R), db - 8); self.add(self.lib['boom'], t, db); self.add(self.lib.get('synth_bell', self.lib['bell']), t + .05, db - 9)
        self.duck_windows = getattr(self, 'duck_windows', []) + [(t - gap, t)]
    def success(self, t, db=-26): self.add(self.lib['level_up'], t, db)
    def fail(self, t, db=-26): self.add(self.lib['womp'], t, db)
    def loudness_hint(self):
        """Rough integrated level; render.py runs ffmpeg loudnorm to -14 LUFS (what the reference reels measure) at mux."""
        return 20 * np.log10(_rms(self.out))
    def save(self, path):
        for t0, t1 in getattr(self, 'duck_windows', []):   # the silence beat before a reveal: pull everything down
            i0, i1 = int(t0 * R), int(t1 * R); self.out[i0:i1] *= .15
        pk = np.abs(self.out).max(); o = self.out / pk * .9 if pk > .9 else self.out; sf.write(path, o, R); return path
