import subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

R = '/workspace/work/rtbp'
B = R + '/brand/final'
EP = R + '/episodes/ep01-sheru-bhai-gareeb'
FONT_X = R + '/brand/fonts/Poppins-ExtraBold.ttf'
FONT_T = R + '/brand/fonts/PlayfairDisplaySC-Black.ttf'
W, H, FPS = 1920, 1080, 30
MAROON = (90, 10, 28); GOLD = (232, 184, 90); CREAM = (250, 232, 214); CRIMSON = (179, 18, 46)
OUT = '/workspace/work/hook/seg'
os.makedirs(OUT, exist_ok=True)

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

studio = Image.open(B + '/studio_wide.png').convert('RGB').resize((W, H), Image.LANCZOS)
studio_bg = studio.filter(ImageFilter.GaussianBlur(14))
studio_bg = Image.blend(studio_bg, Image.new('RGB', (W, H), (25, 2, 8)), 0.45)

def font(p, s):
    return ImageFont.truetype(p, s)

def wrap(draw, text, f, maxw):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def caption(img, text, y=860, size=54, color=(255,255,255)):
    d = ImageDraw.Draw(img)
    f = font(FONT_X, size)
    lines = wrap(d, text, f, 1600)
    lh = 70; y0 = y - (len(lines) - 1) * lh // 2
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f)
        d.text(((W - tw) / 2, y0 + i * lh), l, font=f, fill=color, stroke_width=7, stroke_fill=(0, 0, 0))

def pill(img, name, cx, y):
    d = ImageDraw.Draw(img)
    f = font(FONT_T, 46)
    tw = d.textlength(name, font=f)
    x0 = cx - tw / 2 - 40; x1 = cx + tw / 2 + 40
    d.rounded_rectangle([x0, y, x1, y + 74], radius=37, fill=MAROON, outline=CREAM, width=4)
    d.text((cx - tw / 2, y + 8), name, font=f, fill=GOLD)

def face_card(face_path, name):
    base = studio_bg.copy()
    face = Image.open(face_path).convert('RGB')
    fh = 640; fw = int(face.width * fh / face.height)
    face = face.resize((fw, fh), Image.LANCZOS)
    x = (W - fw) // 2; y = 70
    frame = Image.new('RGB', (fw + 24, fh + 24), GOLD)
    base.paste(frame, (x - 12, y - 12)); base.paste(face, (x, y))
    pill(base, name, W // 2, y + fh - 10)
    return base

def chunks(text, n):
    words = text.split(); k = math.ceil(len(words) / n)
    return [' '.join(words[i:i + k]) for i in range(0, len(words), k)]

def render_still(name, base, d, caps, zoom=(1.0, 1.08), punch_last=False):
    n = int(round(d * FPS)); folder = f'{OUT}/{name}'; os.makedirs(folder, exist_ok=True)
    zmax = 1.25 if punch_last else zoom[1]
    big = base.resize((int(W * zmax), int(H * zmax)), Image.LANCZOS)
    import random; random.seed(1)
    for i in range(n):
        ci = min(len(caps) - 1, int(i / n * len(caps))) if caps else 0
        z = zoom[0] + (zoom[1] - zoom[0]) * i / max(1, n - 1)
        sx = sy = 0
        if punch_last and caps and ci == len(caps) - 1:
            start = int(n * (len(caps) - 1) / len(caps)); k = min(1.0, (i - start) / 6)
            z = z + (1.2 - z) * k
            if i - start < 10: sx, sy = random.randint(-12, 12), random.randint(-8, 8)
        cw, ch = int(W * zmax / z), int(H * zmax / z)
        cx, cy = (big.width - cw) // 2 + sx, (big.height - ch) // 2 + sy
        cx = max(0, min(big.width - cw, cx)); cy = max(0, min(big.height - ch, cy))
        fr = big.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)
        if caps:
            cstart = int(n * ci / len(caps)); age = i - cstart
            size = 54 + max(0, 4 - age) * 4
            col = (255, 214, 90) if (punch_last and ci == len(caps) - 1) else (255, 255, 255)
            caption(fr, caps[ci], size=size, color=col)
        fr.save(f'{folder}/{i:04d}.jpg', quality=90)
    return folder

def enc_frames(folder, audio, out, d):
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{folder}/%04d.jpg']
    if audio: cmd += ['-i', audio]
    else: cmd += ['-f', 'lavfi', '-t', str(d), '-i', 'anullsrc=r=48000:cl=stereo']
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-t', f'{d:.3f}', out]
    subprocess.run(cmd, check=True)

segs = []
# A: leaked chat phone + stamp slam
dA = 1.4
bgA = Image.new('RGB', (W, H), (40, 4, 14)); dd = ImageDraw.Draw(bgA)
import random; random.seed(7)
for _ in range(160):
    x, y = random.randint(0, W), random.randint(0, H); r = random.choice([1, 1, 2]); dd.ellipse([x, y, x + r, y + r], fill=(250, 232, 214))
leak = Image.open(EP + '/screenshots/chat_only/leak3_claude_q2_long_answer.png').convert('RGB')
pw = 1400; ph = int(leak.height * pw / leak.width)
if ph > 820: ph = 820; pw = int(leak.width * ph / leak.height)
leak = leak.resize((pw, ph), Image.LANCZOS)
px, py = (W - pw) // 2, (H - ph) // 2
dd.rounded_rectangle([px - 28, py - 60, px + pw + 28, py + ph + 60], radius=60, fill=(15, 15, 18), outline=GOLD, width=6)
dd.rounded_rectangle([W // 2 - 70, py - 40, W // 2 + 70, py - 26], radius=7, fill=(50, 50, 55))
bgA.paste(leak, (px, py))
st = Image.new('RGBA', (900, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle([5, 5, 895, 195], radius=20, outline=(230, 20, 40), width=14)
f = font(FONT_X, 110); tw = sd.textlength('LEAKED CHAT', font=f)
sd.text(((900 - tw) / 2, 22), 'LEAKED CHAT', font=f, fill=(230, 20, 40))
st = st.rotate(12, expand=True, resample=Image.BICUBIC)
n = int(dA * FPS); fa = f'{OUT}/A'; os.makedirs(fa, exist_ok=True)
for i in range(n):
    fr = bgA.copy()
    if i >= 6:
        k = min(1.0, (i - 6) / 5); sc = 2.4 - 1.4 * k
        s2 = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR)
        ox = oy = 0
        if 11 <= i < 19: ox, oy = random.randint(-14, 14), random.randint(-10, 10)
        fr.paste(s2, ((W - s2.width) // 2 + ox, (H - s2.height) // 2 + oy), s2)
        if 11 <= i < 19:
            fr = fr.crop((20 + ox, 12 + oy, W - 20 + ox, H - 12 + oy)).resize((W, H))
    fr.save(f'{fa}/{i:04d}.jpg', quality=90)
SFX = R + '/production/sfx'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', SFX + '/ding.wav', '-i', SFX + '/thud.wav', '-filter_complex', '[1]adelay=360|360[t];[0][t]amix=inputs=2:duration=longest:normalize=0,apad', '-t', str(dA), f'{OUT}/sfxA.wav'], check=True)
enc_frames(fa, f'{OUT}/sfxA.wav', f'{OUT}/A.mp4', dA); segs.append('A')

# B Claude
dB = dur('/workspace/work/hook/cla_f.wav')
claT = "Tumse ek line ka sawaal poocho to tum bullet points, headings aur 'Great question!' ke saath poora PowerPoint bhej dete ho."
fb = render_still('B', face_card(B + '/expressions/claude/claude_10_skeptical.png', 'CLAUDE'), dB, chunks(claT, 3))
enc_frames(fb, '/workspace/work/hook/cla_f.wav', f'{OUT}/B.mp4', dB); segs.append('B')

# C ChatGPT
dC = dur('/workspace/work/hook/gpt_f.wav')
gptT = "Claude bhai, kam az kam main PowerPoint toh bhejta hoon, tum toh ek jawab dene se pehle itni permission maangte ho ke lagta hai AI nahi, sarkari daftar ho!"
fc = render_still('C', face_card(B + '/expressions/chatgpt/chatgpt_03_laughing.png', 'CHATGPT'), dC, chunks(gptT, 4), punch_last=True)
enc_frames(fc, '/workspace/work/hook/gpt_f.wav', f'{OUT}/C.mp4', dC); segs.append('C')

# D meme gajab beizzati (trim to 2.3s)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', EP + '/meme_clips/16x9/08_gajab_beizzati.mp4', '-t', '2.3', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', f'{OUT}/D.mp4'], check=True)
segs.append('D')

# E Royal Bhai: face 2.6s, then B-roll throne + poor + title
dE = dur('/workspace/work/hook/host_f.wav')
hostT = "Aur ye jhagda shuru hua ek sher ki gareebi se! Aaj ka sawal: agar Sheru Bhai ek din gareeb ho jaye... to kya hoga?"
c = chunks(hostT, 3)
e1 = 2.6
fe = render_still('E1', face_card(B + '/expressions/host/host_02_happy.png', 'ROYAL BHAI'), e1, [c[0]])
enc_frames(fe, None, f'{OUT}/E1v.mp4', e1)
rest = dE - e1 + 0.6
br1 = EP + '/broll/01_sheru_rich_throne.mp4'; br2 = EP + '/broll/02_sheru_fortunes_omni_360p.mp4'
t1 = rest * 0.42; t2 = rest - t1 - 0.6
# caption overlays on broll via drawtext images
def cap_png(text, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caption(im, text); im.save(path)
cap_png(c[1], f'{OUT}/cap1.png'); cap_png(c[2], f'{OUT}/cap2.png')
title = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(title)
tf = font(FONT_T, 120); txt = 'SHERU BHAI GAREEB?'
tw = td.textlength(txt, font=tf)
td.rounded_rectangle([(W - tw) / 2 - 60, 380, (W + tw) / 2 + 60, 560], radius=40, fill=MAROON + (235,), outline=CREAM, width=6)
td.text(((W - tw) / 2, 395), txt, font=tf, fill=GOLD)
title.save(f'{OUT}/title.png')
vf = 'scale=1920:1080:flags=lanczos,unsharp=5:5:0.8,fps=30,format=yuv420p'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br1, '-i', f'{OUT}/cap1.png', '-filter_complex', f'[0:v]trim=0:{t1:.3f},setpts=PTS-STARTPTS,{vf}[v];[v][1]overlay,format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/E2v.mp4'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-i', f'{OUT}/cap2.png', '-i', f'{OUT}/title.png', '-filter_complex',
                f'[0:v]trim=2.55:{2.55 + t2 + 0.6:.3f},setpts=PTS-STARTPTS,{vf}[v];[v][1]overlay=enable=\'lt(t,{t2:.3f})\'[v2];[v2][2]overlay=enable=\'gte(t,{t2:.3f})\',format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/E3v.mp4'], check=True)
with open(f'{OUT}/E.txt', 'w') as fh:
    for p in ['E1v', 'E2v', 'E3v']: fh.write(f"file '{OUT}/{p}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/E.txt', '-c', 'copy', f'{OUT}/Ev.mp4'], check=True)
# audio for E: host VO + low coin/veo sfx from broll at 15%
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/Ev.mp4', '-i', '/workspace/work/hook/host_f.wav', '-i', br1,
                '-filter_complex', f'[2:a]atrim=0:{t1:.3f},volume=0.15,aresample=48000[s];[1:a]apad[h];[h][s]amix=inputs=2:duration=first:normalize=0[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-shortest', f'{OUT}/E.mp4'], check=True)
segs.append('E')

with open(f'{OUT}/all.txt', 'w') as fh:
    for sg in segs: fh.write(f"file '{OUT}/{sg}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/all.txt', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', f'{OUT}/raw.mp4'], check=True)
bounds = []; t = 0
for sg in segs[:-1]:
    t += dur(f'{OUT}/{sg}.mp4'); bounds.append(t)
tot = dur(f'{OUT}/raw.mp4')
mus = R + '/production/music/Fluffing_a_Duck.mp3'
inputs = ['-i', f'{OUT}/raw.mp4', '-i', mus] + sum([['-i', SFX + '/whoosh.wav'] for _ in bounds], [])
fc = f'[1:a]atrim=0:{tot:.3f},volume=0.11,afade=t=in:d=0.6,afade=t=out:st={tot-1.2:.3f}:d=1.2[m];'
wl = []
for k, b in enumerate(bounds):
    ms = int(max(0, b - 0.22) * 1000); fc += f'[{k+2}:a]volume=0.55,adelay={ms}|{ms}[w{k}];'; wl.append(f'[w{k}]')
fc += f'[0:a][m]{"".join(wl)}amix=inputs={2+len(bounds)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a];[0:v]eq=contrast=1.06:saturation=1.12,vignette=PI/5,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '/workspace/work/hook/EP01_hook_v2.mp4'], check=True)
print('DONE', dur('/workspace/work/hook/EP01_hook_v2.mp4'))
