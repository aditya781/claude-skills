"""First look at a folder of media: specs of every file + contact sheets to view with the Read tool.

    python probe.py <folder> <out_dir> [--every 1.0]

Writes <out_dir>/sheet_videos_N.jpg (one row per clip, a thumbnail every --every seconds),
<out_dir>/sheet_photos.jpg and prints duration/size/rotation/audio for each file.
Long screen recordings (> 40 s) get their own sheet with timestamps: use privacy_scan.py on those.
"""
import sys, os, glob, json, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
VID = ('.mp4', '.mov', '.m4v', '.webm'); IMG = ('.jpg', '.jpeg', '.png', '.webp', '.heic')
def info(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', p], capture_output=True, text=True).stdout or '{}')
    v = next((s for s in j.get('streams', []) if s['codec_type'] == 'video'), {}); a = any(s['codec_type'] == 'audio' for s in j.get('streams', []))
    rot = next((sd.get('rotation') for sd in v.get('side_data_list', []) if 'rotation' in sd), 0)
    return dict(w=v.get('width'), h=v.get('height'), rot=rot, dur=round(float(j.get('format', {}).get('duration', 0)), 2), audio=a)
def main():
    src, out = sys.argv[1], sys.argv[2]; every = float(sys.argv[sys.argv.index('--every') + 1]) if '--every' in sys.argv else 1.0
    os.makedirs(out, exist_ok=True); files = sorted(glob.glob(os.path.join(src, '*')))
    vids = [f for f in files if f.lower().endswith(VID)]; imgs = [f for f in files if f.lower().endswith(IMG)]
    fnt = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 16); rows = []
    for f in vids:
        i = info(f); print(f"VIDEO {os.path.basename(f)} | {i['w']}x{i['h']} rot={i['rot']} | {i['dur']}s | audio={i['audio']}")
        tmp = tempfile.mkdtemp(); step = every if i['dur'] <= 40 else max(every, i['dur'] / 40)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'fps={1/step},scale=-2:240', f'{tmp}/%03d.jpg'])
        th = [Image.open(p) for p in sorted(glob.glob(f'{tmp}/*.jpg'))][:16]
        r = Image.new('RGB', (170 + sum(t.width for t in th), 264), (30, 30, 30)); d = ImageDraw.Draw(r); d.text((5, 110), os.path.basename(f)[-22:], font=fnt, fill='white')
        x = 170
        for k, t in enumerate(th): r.paste(t, (x, 0)); d.text((x + 4, 244), f'{k*step:.0f}s', font=fnt, fill='yellow'); x += t.width
        rows.append(r)
    for n in range(0, len(rows), 8):
        grp = rows[n:n + 8]; S = Image.new('RGB', (max(r.width for r in grp), 264 * len(grp)))
        for k, r in enumerate(grp): S.paste(r, (0, 264 * k))
        S.thumbnail((2400, 4000)); S.save(f'{out}/sheet_videos_{n//8+1}.jpg'); print('wrote', f'{out}/sheet_videos_{n//8+1}.jpg')
    if imgs:
        ims = []
        for f in imgs:
            im = Image.open(f).convert('RGB'); print(f'PHOTO {os.path.basename(f)} | {im.width}x{im.height}'); ims.append(im.resize((round(im.width * 400 / im.height), 400)))
        S = Image.new('RGB', (sum(i.width for i in ims), 400)); x = 0
        for i in ims: S.paste(i, (x, 0)); x += i.width
        S.thumbnail((2400, 400)); S.save(f'{out}/sheet_photos.jpg'); print('wrote', f'{out}/sheet_photos.jpg')
if __name__ == '__main__': main()
