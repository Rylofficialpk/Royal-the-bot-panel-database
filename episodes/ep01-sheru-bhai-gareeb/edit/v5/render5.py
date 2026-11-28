import subprocess, os, random
from PIL import Image, ImageDraw, ImageFont
random.seed(5)
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'; MX = R + '/production/sfx/mixkit'; SFX = R + '/production/sfx'
FX = R + '/brand/fonts/Poppins-Bold.ttf'; FXI = R + '/brand/fonts/Poppins-ExtraBoldItalic.ttf'; FXB = R + '/brand/fonts/Poppins-ExtraBold.ttf'; FA = R + '/brand/fonts/Anton-Regular.ttf'; FT = R + '/brand/fonts/PlayfairDisplaySC-Black.ttf'
W, H, FPS = 1920, 1080, 30
MAROON = (90, 10, 28); GOLD = (240, 190, 80); CREAM = (250, 236, 218)
H4 = '/workspace/work/hook4'; OUT = H4 + '/seg5'; os.makedirs(OUT, exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def font(p, s): return ImageFont.truetype(p, s)
_c = {}
def load(p):
    if p not in _c: _c[p] = Image.open(p).convert('RGB').resize((int(W * 1.3), int(H * 1.3)), Image.LANCZOS)
    return _c[p]

PEACH = (250, 160, 95)
def caption(img, text, gold_words=(), size=84, y=700, pop=0):
    from PIL import ImageFilter
    f = font(FX, size + pop); d0 = ImageDraw.Draw(img)
    # wrap to max 2 lines
    words = text.split(); lines = []; cur = []
    for w in words:
        if d0.textlength(' '.join(cur + [w]), font=f) > 1500 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    lh = int((size + pop) * 1.15); y0 = y - (len(lines) - 1) * lh // 2
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    layout = []
    for li, ln in enumerate(lines):
        tot = sum(d0.textlength(w + ' ', font=f) for w in ln) - d0.textlength(' ', font=f); x = (W - tot) / 2
        for w in ln:
            layout.append((x, y0 + li * lh, w)); ds.text((x + 4, y0 + li * lh + 6), w, font=f, fill=(0, 0, 0, 200)); x += d0.textlength(w + ' ', font=f)
    sh = sh.filter(ImageFilter.GaussianBlur(6)); img.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(img)
    for x, yy, w in layout:
        clean = w.strip('.,!?\'"').lower()
        col = PEACH if any(g in clean for g in gold_words) else CREAM
        d.text((x, yy), w, font=f, fill=col, stroke_width=2, stroke_fill=(40, 10, 10))

def stamp_plate(text, size=118):
    f = font(FA, size); tmp = ImageDraw.Draw(Image.new('RGB', (10, 10))); tw = tmp.textlength(text, font=f)
    pw, ph = int(tw + 90), int(size * 1.45)
    pl = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rounded_rectangle([10, 10, pw + 10, ph + 10], radius=18, fill=(240, 214, 150, 255), outline=(70, 20, 10, 255), width=8)
    d.rounded_rectangle([24, 24, pw - 4, ph - 4], radius=12, outline=(120, 50, 20, 255), width=3)
    random.seed(9)
    for _ in range(900):
        x, yv = random.randint(12, pw + 8), random.randint(12, ph + 8); d.point((x, yv), fill=(150, 90, 40, random.randint(40, 120)))
    d.text((55, 10 + (ph - size * 1.22) / 2), text, font=f, fill=(80, 15, 10, 255))
    return pl.rotate(-3, expand=True, resample=Image.BICUBIC)

def nametag(img, name):
    d = ImageDraw.Draw(img); f = font(FT, 40); tw = d.textlength(name, font=f)
    d.rounded_rectangle([60, 60, 60 + tw + 60, 128], radius=34, fill=MAROON, outline=CREAM, width=4)
    d.text((90, 66), name, font=f, fill=GOLD)

def render(name, d, shots, caps, extra=None):
    """shots: (img, t0, t1, mode, tag); caps: (text, t0, t1, gold_words)"""
    n = int(round(d * FPS)); folder = f'{OUT}/{name}'; os.makedirs(folder, exist_ok=True)
    for i in range(n):
        t = i / FPS
        img, t0, t1, mode, tag = next((s for s in shots if s[1] <= t < s[2]), shots[-1])
        p = min(1, max(0, (t - t0) / max(0.01, t1 - t0))); big = load(img); sx = sy = 0
        if mode == 'in': z = 1.02 + 0.07 * p
        elif mode == 'out': z = 1.10 - 0.07 * p
        elif mode == 'punch':
            z = 1.0 + 0.2 * min(1, (t - t0) / 0.15)
            if t - t0 < 0.3: sx, sy = random.randint(-14, 14), random.randint(-9, 9)
        else: z = 1.05
        cw, ch = int(W * 1.3 / z), int(H * 1.3 / z)
        cx = max(0, min(big.width - cw, (big.width - cw) // 2 + sx)); cy = max(0, min(big.height - ch, (big.height - ch) // 2 + sy))
        fr = big.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)
        if tag: nametag(fr, tag)
        for (txt, c0, c1, gw) in caps:
            if c0 <= t < c1:
                age = (t - c0) * FPS; caption(fr, txt, gw, pop=int(max(0, 3 - age) * 5))
        if extra: extra(fr, t)
        fr.save(f'{folder}/{i:04d}.jpg', quality=90)
    return folder

def enc(folder, audio, out, d):
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{folder}/%04d.jpg']
    cmd += (['-i', audio, '-af', 'apad'] if audio else ['-f', 'lavfi', '-t', str(d), '-i', 'anullsrc=r=48000:cl=stereo'])
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-t', f'{d:.3f}', out]
    subprocess.run(cmd, check=True)

vf = 'scale=1920:1080:flags=lanczos,unsharp=5:5:0.8,fps=30,format=yuv420p'
def overlay_png(text, path, size=110, y=420):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font(FT, size); tw = d.textlength(text, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 55, y, (W + tw) / 2 + 55, y + size + 60], radius=40, fill=MAROON + (240,), outline=CREAM, width=6)
    d.text(((W - tw) / 2, y + 14), text, font=f, fill=GOLD); im.save(path)

ev = []; segs = []; T = 0.0
# S1 Sheru rich -> calculator ZERO
br1 = EP + '/broll/01_sheru_rich_throne.mp4'; br2 = EP + '/broll/02_sheru_fortunes_omni_360p.mp4'; br3 = EP + '/broll/03_sheru_calculator_zero.mp4'
overlay_png('BANK BALANCE: ZERO?', f'{OUT}/zero.png', size=100, y=60)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br1, '-vf', 'trim=0.3:3.8,setpts=PTS-STARTPTS,' + vf, '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/S1a.mp4'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br3, '-loop', '1', '-t', '1.7', '-i', f'{OUT}/zero.png', '-filter_complex',
                f"[0:v]trim=3.0:4.7,setpts=PTS-STARTPTS,{vf}[v];[1]format=rgba,scale=w='iw*max(1,min(1.5,1.5-3*(t-0.15)))':h='ih*max(1,min(1.5,1.5-3*(t-0.15)))':eval=frame[z];[v][z]overlay=x='(W-w)/2':y=0:enable='gte(t,0.15)',format=yuv420p",
                '-an', '-c:v', 'libx264', '-crf', '18', '-t', '1.7', f'{OUT}/S1b.mp4'], check=True)
with open(f'{OUT}/s1.txt', 'w') as fh: fh.write(f"file '{OUT}/S1a.mp4'\nfile '{OUT}/S1b.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/s1.txt', '-i', H4 + '/sheru_song_a.wav', '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ac', '2', '-ar', '48000', '-shortest', f'{OUT}/S1.mp4'], check=True)
ev += [(0.0, MX + '/coins_clinking.mp3', 0.45), (1.6, MX + '/coins_clinking.mp3', 0.35), (3.35, MX + '/vinyl_stop_scratch.mp3', 0.5), (3.55, MX + '/impact_whoosh_deep.mp3', 0.5), (3.8, MX + '/buzzer_wrong.mp3', 0.3)]
segs.append('S1'); T += dur(f'{OUT}/S1.mp4')

# S2 Claude trimmed
cla = H4 + '/cla_f.wav'; d2 = dur(cla); cut = d2 * 0.42
shots = [(FR + '/claude_skeptical.png', 0, d2 - 1.0, 'in', 'CLAUDE'), (FR + '/chatgpt_shock.png', d2 - 1.0, d2 + 0.2, 'punch', 'CHATGPT')]
caps = [("Tumse ek line ka sawaal poocho...", 0, cut, ()), ("...to tum poora PowerPoint bhej dete ho!", cut, d2 + 0.2, ('powerpoint',))]
enc(render('S2', d2 + 0.2, shots, caps), cla, f'{OUT}/S2.mp4', d2 + 0.2)
ev += [(T - 0.15, MX + '/whoosh_cinematic_fast.mp3', 0.45), (T + d2 - 1.0, MX + '/gasp_cartoon_surprise.mp3', 0.7)]
segs.append('S2'); T += d2 + 0.2

# S3 ChatGPT trimmed: stamp plate punchline
gpt = H4 + '/gpt_f.wav'; d3 = dur(gpt); pl = d3 - 2.3
plate = stamp_plate('SARKARI DAFTAR HO!')
def stampfx(fr, t):
    if t >= pl + 0.75:
        k = min(1, (t - pl - 0.75) / 0.12); sc = 1.6 - 0.6 * k
        p2 = plate.resize((int(plate.width * sc), int(plate.height * sc)), Image.BILINEAR)
        fr.paste(p2, ((W - p2.width) // 2, 820 - p2.height // 2), p2)
c1 = pl * 0.5
shots = [(FR + '/chatgpt_talk.png', 0, pl, 'in', 'CHATGPT'), (FR + '/chatgpt_smug.png', pl, d3, 'punch', 'CHATGPT')]
caps = [("...tum toh ek jawab dene se pehle", 0, c1, ()), ("itni permission maangte ho ke lagta hai...", c1, pl, ('permission',)), ("AI nahi,", pl, d3, ())]
enc(render('S3', d3, shots, caps, extra=stampfx), gpt, f'{OUT}/S3.mp4', d3)
ev += [(T - 0.1, MX + '/pop_click.mp3', 0.45), (T + pl, MX + '/whoosh_fast_transition.mp3', 0.35), (T + pl + 0.75, MX + '/impact_whoosh_deep.mp3', 0.6), (T + pl + 0.78, SFX + '/thud.wav', 0.9)]
segs.append('S3'); T += d3

# S3L CHAT LEAK: phone slides up with Claude's real long answers, fast scroll, stamp, record scratch; Claude shock inset
dL = 2.2
leakA = Image.open(EP + '/screenshots/chat_only/leak1_claude_q1_no_white_lion.png').convert('RGB')
leakB = Image.open(EP + '/screenshots/chat_only/leak3_claude_q2_long_answer.png').convert('RGB')
sw = 640
la = leakA.resize((sw, int(leakA.height * sw / leakA.width))); lb = leakB.resize((sw, int(leakB.height * sw / leakB.width)))
strip = Image.new('RGB', (sw, (la.height + lb.height) * 2 + 40), (33, 33, 33))
yy = 0
for im in (la, lb, la, lb): strip.paste(im, (0, yy)); yy += im.height + 10
sh_ = 880; studio_bl = load(FR + '/claude_shock.png').resize((W, H)).filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(10))
stampL = Image.new('RGBA', (760, 170), (0, 0, 0, 0)); sdl = ImageDraw.Draw(stampL)
sdl.rounded_rectangle([5, 5, 755, 165], radius=18, outline=(230, 20, 40), width=12); fL = font(FXB, 92); twl = sdl.textlength('CHAT LEAK!', font=fL)
sdl.text(((760 - twl) / 2, 18), 'CHAT LEAK!', font=fL, fill=(230, 20, 40)); stampL = stampL.rotate(10, expand=True, resample=Image.BICUBIC)
nL = int(dL * FPS); fl = f'{OUT}/S3L'; os.makedirs(fl, exist_ok=True)
for i in range(nL):
    t = i / FPS; fr = studio_bl.copy(); d = ImageDraw.Draw(fr)
    k = min(1, t / 0.25); py = int(H + 40 - (H + 40 - 100) * (1 - (1 - k) ** 3))
    px = (W - (sw + 40)) // 2
    d.rounded_rectangle([px, py, px + sw + 40, py + sh_ + 60], radius=50, fill=(12, 12, 14), outline=GOLD, width=6)
    off = int(max(0, t - 0.35) * 520) % max(1, strip.height - sh_)
    fr.paste(strip.crop((0, off, sw, off + sh_)), (px + 20, py + 40))
    if t > 0.6:
        kk = min(1, (t - 0.6) / 0.12); sc = 2.0 - kk; s2 = stampL.resize((int(stampL.width * sc), int(stampL.height * sc)), Image.BILINEAR)
        fr.paste(s2, ((W - s2.width) // 2, 430 - s2.height // 2), s2)
    if t > 0.9: caption(fr, "Claude ka 'ek line' wala jawab", ('ek', 'line'), size=70, y=960)
    if 0.6 < t < 0.9: fr = fr.crop((16, 10, W - 16, H - 10)).resize((W, H))
    fr.save(f'{fl}/{i:04d}.jpg', quality=90)
enc(fl, None, f'{OUT}/S3L.mp4', dL)
ev += [(T, MX + '/whoosh_cinematic_fast.mp3', 0.5), (T + 0.35, MX + '/vinyl_stop_scratch.mp3', 0.5), (T + 0.6, MX + '/camera_shutter.mp3', 0.9), (T + 0.62, SFX + '/thud.wav', 0.8), (T + 1.0, MX + '/crowd_laugh.mp3', 0.6)]
segs.append('S3L'); T += dL

# S4 Royal Bhai mic-down reaction
enc(render('S4', 1.2, [(FR + '/host_mic_down_look.png', 0, 1.2, 'in', 'ROYAL BHAI')], []), None, f'{OUT}/S4.mp4', 1.2)
segs.append('S4'); T += 1.2

# S5 question -> end card JEB KHAALI / AB KYA -> callback on Claude
host = H4 + '/host_f.wav'; d5 = dur(host); q = d5 * 0.66; a = 1.3; hold = 0.6
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', host, '-af', f"atrim=0:{q:.3f},apad=pad_dur={hold}", '-ar', '48000', '-ac', '2', f'{OUT}/h1.wav'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', host, '-af', f"atrim={q:.3f},asetpts=PTS-STARTPTS", '-ar', '48000', '-ac', '2', f'{OUT}/h2.wav'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/h1.wav', '-i', f'{OUT}/h2.wav', '-filter_complex', '[0][1]concat=n=2:v=0:a=1', f'{OUT}/host5.wav'], check=True)
render('S5a', a, [(FR + '/host_talk.png', 0, a, 'in', 'ROYAL BHAI')], [("Aaj ka sawaal:", 0, a, ('sawaal',))])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/S5a/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5a.mp4'], check=True)
b = q - a + hold
# end card frames over footpath wallet clip
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-vf', f'trim=2.58:4.9,setpts=PTS-STARTPTS,{vf},tpad=stop_mode=clone:stop_duration=3,trim=0:{b:.3f}', f'{OUT}/S5b_%04d.jpg'], check=True)
import glob
fb = sorted(glob.glob(f'{OUT}/S5b_*.jpg')); fb5 = f'{OUT}/S5b'; os.makedirs(fb5, exist_ok=True)
fJ = font(FXB, 120); fK = font(FXI, 250)
def gradtext(fr, text, f, x, y, c1, c2, stroke=10):
    from PIL import ImageFilter
    dd = ImageDraw.Draw(fr); bb = dd.textbbox((x, y), text, font=f, stroke_width=stroke)
    sh = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 10, y + 14), text, font=f, fill=(0, 0, 0, 210), stroke_width=stroke, stroke_fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); fr.paste(sh, (0, 0), sh)
    dd.text((x, y), text, font=f, fill=(60, 15, 10), stroke_width=stroke, stroke_fill=(60, 15, 10))
    mask = Image.new('L', fr.size, 0); ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    grad = Image.new('RGB', fr.size); gd = ImageDraw.Draw(grad)
    for yy in range(bb[1], bb[3] + 1):
        r = (yy - bb[1]) / max(1, bb[3] - bb[1]); gd.line([(0, yy), (W, yy)], fill=tuple(int(c1[j] + (c2[j] - c1[j]) * r) for j in range(3)))
    fr.paste(grad, (0, 0), mask)
tAB = q - a - 0.5
for i, p in enumerate(fb):
    t = i / FPS; fr = Image.open(p).convert('RGB')
    if t >= 0.15:
        k = min(1, (t - 0.15) / 0.12); xo = int(-300 * (1 - k))
        gradtext(fr, 'JEB KHAALI.', fJ, 70 + xo, 150, (255, 255, 255), (235, 225, 210), stroke=8)
    if t >= tAB:
        k = min(1, (t - tAB) / 0.14); sc = 1.5 - 0.5 * k
        fK2 = font(FXI, int(250 * sc)); gradtext(fr, 'AB KYA?', fK2, 50, 330 - int(60 * (sc - 1)), (255, 214, 150), (245, 120, 60), stroke=12)
    fr.save(f'{fb5}/{i:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{fb5}/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5b.mp4'], check=True)
cc = d5 - q + 0.5
render('S5c', cc, [(FR + '/claude_skeptical.png', 0, cc, 'punch', 'CLAUDE')], [("Claude bhai... ek line mein?", 0, cc, ('ek', 'line'))])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/S5c/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5c.mp4'], check=True)
with open(f'{OUT}/s5.txt', 'w') as fh:
    for p in ['S5a', 'S5b', 'S5c']: fh.write(f"file '{OUT}/{p}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/s5.txt', '-i', f'{OUT}/host5.wav', '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-shortest', f'{OUT}/S5.mp4'], check=True)
ev += [(T + a, MX + '/trombone_disappoint.mp3', 0.4), (T + a + 0.15, MX + '/whoosh_fast_transition.mp3', 0.35), (T + a + tAB, MX + '/impact_big_cinematic.mp3', 0.5), (T + a + b, MX + '/whoosh_cinematic_fast.mp3', 0.4), (T + a + b + cc - 0.4, MX + '/crowd_laugh.mp3', 0.45)]
segs.append('S5'); T += dur(f'{OUT}/S5.mp4')

with open(f'{OUT}/all.txt', 'w') as fh:
    for s in segs: fh.write(f"file '{OUT}/{s}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/all.txt', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', f'{OUT}/raw.mp4'], check=True)
tot = dur(f'{OUT}/raw.mp4'); mus = R + '/production/music/Fluffing_a_Duck.mp3'
inputs = ['-i', f'{OUT}/raw.mp4', '-i', mus]; fc = ''; lab = []
for k, (t, f, v) in enumerate(ev):
    inputs += ['-i', f]; ms = int(max(0, t) * 1000)
    fc += f'[{k + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}];'; lab.append(f'[s{k}]')
fc += f'[1:a]aresample=48000,atrim=0:{tot:.3f},volume=0.10,afade=t=in:d=0.4,afade=t=out:st={tot - 0.8:.3f}:d=0.8[m];'
fc += f'[0:a][m]{"".join(lab)}amix=inputs={2 + len(lab)}:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a];[0:v]eq=contrast=1.07:saturation=1.14,vignette=PI/5,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', H4 + '/EP01_hook_v5.mp4'], check=True)
print('DONE', dur(H4 + '/EP01_hook_v5.mp4'))
