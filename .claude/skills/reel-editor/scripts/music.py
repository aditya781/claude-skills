"""Pull the music (no vocals) out of a reference reel, to reuse its track under a new voiceover.

    python music.py <reference.mp4> <out_dir>      ->  <out_dir>/music.wav
Needs: bash setup.sh --music  (demucs, CPU; ~1 min per 30 s of audio).
Play the result before using it: faint speech can survive the separation.
"""
import sys, os, subprocess, glob, shutil
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); wav = f'{out}/ref.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '2', '-ar', '44100', wav], check=True)
subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-d', 'cpu', '-o', f'{out}/sep', wav], check=True)
nv = glob.glob(f'{out}/sep/*/ref/no_vocals.wav')[0]; shutil.copy(nv, f'{out}/music.wav'); print('wrote', f'{out}/music.wav')
