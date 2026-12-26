"""Prepare a voiceover (e.g. ElevenLabs mp3): word timings + tighter pauses.

    python voice.py <voice.mp3> <out_dir> [--lang hi] [--keep-pauses]

Writes <out_dir>/vo.wav (pauses > 0.24 s shortened to ~0.24-0.32 s, loudness normalised),
<out_dir>/words.json  [[start_s, end_s, word], ...]  in the NEW timeline,
and prints the words with times so the edit can be cut on them.
Needs: bash setup.sh --voice  (faster-whisper; first run downloads the 'small' model).
Never generate a voice with TTS — the user supplies the voice (their recording or ElevenLabs).
"""
import sys, os, json, subprocess
import numpy as np, soundfile as sf
def main():
    src, out = sys.argv[1], sys.argv[2]; lang = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else 'hi'
    os.makedirs(out, exist_ok=True); raw = f'{out}/vo_raw.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '44100', raw], check=True)
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8'); segs, _ = m.transcribe(raw, language=lang, word_timestamps=True)
    words = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
    a, r = sf.read(raw); h = int(.02 * r)
    if '--keep-pauses' in sys.argv:
        v = a; mp = lambda x: x
    else:
        db = 20 * np.log10(np.array([np.sqrt((a[i:i + h] ** 2).mean()) for i in range(0, len(a) - h, h)]) + 1e-9)
        P = []; s = None
        for k, sil in enumerate(db < -40):
            if sil and s is None: s = k
            if not sil and s is not None:
                if k - s >= 12: P.append((s * .02, k * .02))
                s = None
        parts = []; segs_ = []; t = 0; cur = 0.0
        for ps, pe in P:
            parts.append(a[int(cur * r):int(ps * r)]); segs_.append((cur, ps, t)); t += ps - cur
            k = min(.24 if pe - ps < 1.0 else .32, pe - ps); mid = (ps + pe) / 2; parts.append(a[int((mid - k / 2) * r):int((mid + k / 2) * r)]); t += k; cur = pe
        parts.append(a[int(cur * r):]); segs_.append((cur, len(a) / r, t)); v = np.concatenate(parts)
        def mp(x):
            for s0, s1, n0 in segs_:
                if s0 - 1e-6 <= x <= s1 + 1e-6: return n0 + x - s0
            nx = [n0 for s0, s1, n0 in segs_ if s0 >= x]; return nx[0] if nx else t
    v = v / (np.sqrt((v ** 2).mean()) + 1e-9) * 10 ** (-18 / 20); v *= min(1, .95 / np.abs(v).max()); sf.write(f'{out}/vo.wav', v, r)
    W2 = [(round(mp(s), 2), round(mp(e), 2), w) for s, e, w in words]; json.dump(W2, open(f'{out}/words.json', 'w'), ensure_ascii=False)
    print(f'duration {len(v)/r:.2f}s (was {len(a)/r:.2f}s)'); print(' '.join(f'{s}:{w}' for s, e, w in W2))
if __name__ == '__main__': main()
