"""Render a reel script in parallel chunks, mux the audio, verify, and make a frame strip to look at.

Your reel script must define:   TOT (seconds)   and   frame(i) -> PIL.Image RGB 1080x1920
and, for previews, nothing else. Then:

    python render.py preview <reel.py> 0.5 3 7.9 ...          -> <reel dir>/preview.jpg  (frames at those times)
    python render.py render  <reel.py> <mix.wav> <out.mp4> [--jobs 6]
        -> renders chunks in parallel, concatenates, muxes AAC audio, prints video/audio durations,
           writes <reel dir>/final_strip.jpg sampled from the FINAL file. Look at it before reporting.
"""
import sys, os, subprocess, runpy, json, math
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def load(script):
    os.chdir(os.path.dirname(os.path.abspath(script)))
    return runpy.run_path(os.path.abspath(script), run_name='reel')

def chunk(script, a, b, out):
    g = load(script); fr = g['frame']
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(a, b): ff.stdin.write(fr(i).convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()

def dur(p, kind):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', kind, '-show_entries', 'stream=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()
    return float(r.split()[0]) if r else 0.0

def main():
    mode, script = sys.argv[1], os.path.abspath(sys.argv[2]); d = os.path.dirname(script)
    if mode == 'preview':
        from kit import contact_sheet
        g = load(script); ts = [float(x) for x in sys.argv[3:]]
        contact_sheet([g['frame'](int(t * 30)) for t in ts], ts).save(f'{d}/preview.jpg'); print('wrote', f'{d}/preview.jpg'); return
    if mode == '_chunk': chunk(script, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]); return
    mix, out = os.path.abspath(sys.argv[3]), os.path.abspath(os.path.expanduser(sys.argv[4])); jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 6
    N = int(load(script)['TOT'] * 30); per = math.ceil(N / jobs); parts = []; procs = []
    for k in range(jobs):
        a, b = k * per, min(N, (k + 1) * per)
        if a >= b: break
        p = f'{d}/_chunk{k}.mp4'; parts.append(p); procs.append(subprocess.Popen([sys.executable, __file__, '_chunk', script, str(a), str(b), p]))
    for p in procs: p.wait()
    open(f'{d}/_list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{d}/_list.txt', '-c', 'copy', f'{d}/_video.mp4'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{d}/_video.mp4', '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    for p in parts + [f'{d}/_list.txt', f'{d}/_video.mp4']: os.remove(p)
    vd, ad = dur(out, 'v:0'), dur(out, 'a:0'); print(f'{out}\nvideo {vd:.2f}s  audio {ad:.2f}s  {"OK" if abs(vd-ad) < .15 else "MISMATCH"}')
    ts = [round(vd * k / 12 + .2, 2) for k in range(12)]; ims = []
    for t in ts:
        f = f'{d}/_s.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', out, '-frames:v', '1', '-vf', 'scale=180:320', f]); ims.append(Image.open(f).copy())
    from kit import contact_sheet
    contact_sheet(ims, ts, cols=12, w=180).save(f'{d}/final_strip.jpg'); os.remove(f'{d}/_s.png'); print('wrote', f'{d}/final_strip.jpg')
if __name__ == '__main__': main()
