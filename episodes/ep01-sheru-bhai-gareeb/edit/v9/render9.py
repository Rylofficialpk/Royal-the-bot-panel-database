import subprocess, os, random, glob, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
random.seed(5)
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'
MX = R + '/production/sfx/mixkit'; SFX = R + '/production/sfx'; FD = R + '/brand/fonts/'
W, H, FPS = 1920, 1080, 30
CREAM = (250, 236, 218); OUTL = (55, 14, 14); MAROON = (90, 10, 28)
H4 = '/workspace/work/hook4'; OUT = H4 + '/seg9'; os.makedirs(OUT, exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def F(name, s): return ImageFont.truetype(FD + name, s)
_c = {}
def load(p):
    if p not in _c: _c[p] = Image.open(p).convert('RGB').resize((int(W * 1.3), int(H * 1.3)), Image.LANCZOS)
    return _c[p]

CAP = 80; CY = 975
def shadow_text(img, xy, text, f, fill, stroke=3):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 7), text, font=f, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(6)); img.paste(sh, (0, 0), sh)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=OUTL)

# ---- special word widgets (Royal's caption sheet) ----
def w_slide(word, f, age):
    """Claude: joke word on terracotta PowerPoint slide; opens in 0.15s"""
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(word, font=f); hgt = int(f.size * 1.35)
    wdt = int(tw + f.size * 1.6); im = Image.new('RGBA', (wdt + 20, hgt + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 6, wdt + 10, hgt + 6], radius=10, fill=(200, 86, 52), outline=(120, 40, 20), width=5)
    d.rectangle([14, 10, wdt + 6, 22], fill=(225, 120, 80))
    cx, cy, r = 10 + int(f.size * 0.55), 6 + hgt // 2 - 8, int(f.size * 0.26)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 236, 218)); d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, 0, fill=(200, 86, 52))
    for k in range(3): d.line([cx - r, cy + r + 10 + k * 8, cx + r, cy + r + 10 + k * 8], fill=(250, 236, 218), width=3)
    d.text((10 + int(f.size * 1.15), 6 + (hgt - f.size * 1.2) / 2), word, font=f, fill=(255, 245, 232))
    d.line([wdt // 2 + 10, hgt + 6, wdt // 2 + 10, hgt + 22], fill=(180, 140, 80), width=3); d.ellipse([wdt // 2 + 4, hgt + 20, wdt // 2 + 16, hgt + 32], outline=(180, 140, 80), width=3)
    k = min(1, age / 0.15); sx = max(0.05, k)
    return im.resize((max(1, int(im.width * sx)), im.height)) if k < 1 else im, im.width
def w_form(word, f, age):
    """ChatGPT: word in cream approval-form box with empty checkbox"""
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(word, font=f); hgt = int(f.size * 1.3)
    wdt = int(tw + f.size * 1.7); im = Image.new('RGBA', (wdt + 20, hgt + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([10, 6, wdt + 10, hgt + 6], fill=(248, 238, 214), outline=(90, 40, 30), width=4)
    d.line([18, 14, 18 + 40, 14], fill=(150, 110, 80), width=2)
    d.text((26, 6 + (hgt - f.size * 1.2) / 2), word, font=f, fill=(80, 20, 15))
    bx = wdt - int(f.size * 0.85); by = 6 + hgt // 2 - int(f.size * 0.3); bs = int(f.size * 0.6)
    d.rectangle([bx, by, bx + bs, by + bs], outline=(80, 20, 15), width=4)
    k = min(1, age / 0.12); s = 0.6 + 0.4 * k
    return (im.resize((int(im.width * s), int(im.height * s))) if k < 1 else im), im.width

def caption(img, parts, t_line, y=CY, size=CAP, underline=None):
    """parts: list of (text, kind, t_on) kind in normal|slide|form ; underline: (word_index, t_on) copper line (host)"""
    f = F('Poppins-Bold.ttf', size); d0 = ImageDraw.Draw(img)
    items = []
    for (txt, kind, t_on) in parts:
        if kind == 'normal':
            for w in txt.split(): items.append(('w', w, d0.textlength(w, font=f)))
        else:
            age = t_line - t_on
            if age < 0: items.append(('w', txt, d0.textlength(txt, font=f)))
            else:
                im, fullw = (w_slide if kind == 'slide' else w_form)(txt, f, age); items.append(('im', im, fullw))
    sp = d0.textlength(' ', font=f)
    # wrap into lines max 1650
    lines = [[]]; cw = 0
    for it in items:
        if cw + it[2] > 1800 and lines[-1]: lines.append([]); cw = 0
        lines[-1].append(it); cw += it[2] + sp
    lh = int(size * 1.4); y0 = y - (len(lines) - 1) * lh // 2; wi = 0
    for li, ln in enumerate(lines):
        tot = sum(it[2] for it in ln) + sp * (len(ln) - 1); x = (W - tot) / 2; yy = y0 + li * lh
        for it in ln:
            if it[0] == 'w':
                shadow_text(img, (x, yy), it[1], f, CREAM)
                if underline and wi in underline[0] and t_line >= underline[1]:
                    k = min(1, (t_line - underline[1]) / 0.3); x1 = x + it[2] * k
                    dd = ImageDraw.Draw(img); dd.line([x - 6, yy + size * 1.32, x1 + 6, yy + size * 1.32], fill=(206, 128, 70), width=8)
                    if wi == underline[0][-1] and k >= 1:
                        cx = (x + x1) / 2; cy0 = yy + size * 1.32 + 14
                        for r in (16, 30, 44): dd.arc([cx - r, cy0 - r // 2, cx + r, cy0 + r], 20, 160, fill=(206, 128, 70), width=5)
            else:
                im = it[1]; img.paste(im, (int(x + (it[2] - im.width) / 2), int(yy - 12)), im)
            x += it[2] + sp; wi += 1

def stamp_plate(text, size=124):
    f = F('Anton-Regular.ttf', size); tw = ImageDraw.Draw(Image.new('RGB', (4, 4))).textlength(text, font=f)
    pw, ph = int(tw + 100), int(size * 1.45); pl = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    for yy in range(10, ph + 10):
        r = (yy - 10) / ph; d.line([(10, yy), (pw + 10, yy)], fill=(int(250 - 30 * r), int(206 - 40 * r), int(110 - 40 * r), 255))
    d.rounded_rectangle([10, 10, pw + 10, ph + 10], radius=16, outline=(110, 55, 20, 255), width=9)
    d.rounded_rectangle([24, 24, pw - 4, ph - 4], radius=10, outline=(150, 85, 35, 255), width=3)
    rnd = random.Random(9)
    for _ in range(1400): d.point((rnd.randint(12, pw + 8), rnd.randint(12, ph + 8)), fill=(150, 90, 40, rnd.randint(30, 110)))
    d.text((60, 10 + (ph - size * 1.22) / 2), text, font=f, fill=(95, 20, 14, 255))
    return pl.rotate(-3, expand=True, resample=Image.BICUBIC)
PLATE = stamp_plate('SARKARI DAFTAR HO!')

def frame_shot(img, mode, p, tt):
    big = load(img); sx = sy = 0
    if mode == 'in': z = 1.02 + 0.07 * p
    elif mode == 'out': z = 1.10 - 0.07 * p
    elif mode == 'punch':
        z = 1.0 + 0.2 * min(1, tt / 0.15)
        if tt < 0.3: sx, sy = random.randint(-14, 14), random.randint(-9, 9)
    else: z = 1.05
    cw, ch = int(W * 1.3 / z), int(H * 1.3 / z)
    cx = max(0, min(big.width - cw, (big.width - cw) // 2 + sx)); cy = max(0, min(big.height - ch, (big.height - ch) // 2 + sy))
    return big.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)

def render(name, d, shots, capfn=None, extra=None):
    n = int(round(d * FPS)); folder = f'{OUT}/{name}'; os.makedirs(folder, exist_ok=True)
    for i in range(n):
        t = i / FPS
        img, t0, t1, mode = next((s for s in shots if s[1] <= t < s[2]), shots[-1])
        fr = frame_shot(img, mode, min(1, max(0, (t - t0) / max(0.01, t1 - t0))), t - t0)
        if capfn: capfn(fr, t)
        if extra: extra(fr, t)
        fr.save(f'{folder}/{i:04d}.jpg', quality=90)
    vid = f'{OUT}/{name}.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{folder}/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', vid], check=True)
    return n / FPS

vf = 'scale=1920:1080:flags=lanczos,unsharp=5:5:0.8,fps=30,format=yuv420p'
def clip(src, a, b, out, extra_vf=''):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', f'trim={a}:{b},setpts=PTS-STARTPTS,{vf}{extra_vf}', '-an', '-c:v', 'libx264', '-crf', '18', out], check=True)
    return dur(out)

aud = []   # (t, file, vol)
segs = []; T = 0.0
br1 = EP + '/broll/01_sheru_rich_throne.mp4'; br2 = EP + '/broll/02_sheru_fortunes_omni_360p.mp4'; br3 = EP + '/broll/03_sheru_calculator_zero.mp4'

# S1 Sheru sings on throne -> calculator zero (no captions)
d = clip(br1, 0.3, 3.8, f'{OUT}/S1a.mp4'); segs.append('S1a')
aud += [(0.0, H4 + '/sheru_trend_a.wav', 1.0), (0.0, MX + '/coins_clinking.mp3', 0.4), (1.6, MX + '/coins_clinking.mp3', 0.3)]
T += d
d = clip(br3, 3.0, 4.7, f'{OUT}/S1b.mp4'); segs.append('S1b')
aud += [(T - 0.15, MX + '/vinyl_stop_scratch.mp3', 0.5), (T + 0.05, MX + '/impact_whoosh_deep.mp3', 0.5), (T + 0.3, MX + '/buzzer_wrong.mp3', 0.3)]
T += d

# S2 Claude
cla = H4 + '/cla_f.wav'; d2 = dur(cla); PP = 3.34
def capC(fr, t):
    if t < 2.38: caption(fr, [("Tumse ek line ka sawaal poocho...", 'normal', 0)], t)
    else: caption(fr, [("...to tum poora", 'normal', 0), ("PowerPoint", 'slide', PP), ("bhej dete ho!", 'normal', 0)], t)
dd = render('S2', d2 + 0.25, [(FR + '/claude_skeptical.png', 0, PP, 'in'), (FR + '/chatgpt_shock.png', PP, 99, 'punch')], capC)
aud += [(T, cla, 1.0), (T - 0.15, MX + '/whoosh_cinematic_fast.mp3', 0.4), (T + PP, MX + '/pop_click.mp3', 0.5), (T + PP + 0.05, MX + '/gasp_cartoon_surprise.mp3', 0.6)]
segs.append('S2'); T += dd

# S3 ChatGPT
gpt = H4 + '/gpt_f.wav'; d3 = dur(gpt); PM = 2.72; AI = 5.74; DF = 7.24
def capG(fr, t):
    if t < 2.28: caption(fr, [("...tum toh ek jawab dene se pehle", 'normal', 0)], t)
    elif t < 4.05: caption(fr, [("itni", 'normal', 0), ("permission", 'form', PM), ("maangte ho,", 'normal', 0)], t)
    elif t < AI: caption(fr, [("ke lagta hai...", 'normal', 0)], t)
    elif t < DF: caption(fr, [("AI nahi,", 'normal', 0)], t)
    else:
        caption(fr, [("AI nahi,", 'normal', 0)], t, y=560)
        k = min(1, (t - DF) / 0.12); sc = 1.7 - 0.7 * k
        p2 = PLATE.resize((int(PLATE.width * sc), int(PLATE.height * sc)), Image.BILINEAR)
        ox, oy = ((random.randint(-10, 10), random.randint(-6, 6)) if 0.12 < t - DF < 0.35 else (0, 0))
        fr.paste(p2, ((W - p2.width) // 2 + ox, 790 - p2.height // 2 + oy), p2)
dd = render('S3', d3 + 0.4, [(FR + '/chatgpt_talk.png', 0, AI, 'in'), (FR + '/chatgpt_smug.png', AI, d3 + 0.1, 'punch'), (FR + '/claude_shock.png', d3 + 0.1, 99, 'still')], capG)
aud += [(T, gpt, 1.0), (T + PM, MX + '/pop_click.mp3', 0.6), (T + AI, MX + '/whoosh_fast_transition.mp3', 0.3), (T + DF, MX + '/impact_whoosh_deep.mp3', 0.6), (T + DF + 0.02, SFX + '/thud.wav', 0.9)]
segs.append('S3'); T += dd

# MEME: real 'Ruko zara' clip (trimmed to speech) as setup for the proof
MEME = EP + '/meme_clips/16x9/01_ruko_zara.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', MEME, '-loop', '1', '-i', FR + '/studio_wide_3_seated.png', '-loop', '1', '-i', H4 + '/mask_meme.png', '-filter_complex', "[0:v]trim=0.55:2.86,setpts=PTS-STARTPTS,fps=30,crop=608:1076:656:2,scale=508:900,format=rgba[mm];[2:v]format=gray,scale=508:900[mk];[mm][mk]alphamerge[m];[1:v]scale=1920:1080,boxblur=18:2,eq=brightness=-0.08,fps=30[bg];[bg][m]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p", '-t', '2.3', '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/M1.mp4'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', MEME, '-af', 'atrim=0.55:2.86,asetpts=PTS-STARTPTS,afade=t=out:st=2.2:d=0.1', '-ar', '48000', '-ac', '2', f'{OUT}/M1.wav'], check=True)
segs.append('M1'); aud += [(T, f'{OUT}/M1.wav', 1.0), (T, MX + '/whoosh_fast_transition.mp3', 0.3)]; T += dur(f'{OUT}/M1.mp4')

# S3L CHAT LEAK phone (no caption)
dL = 1.8
leakA = Image.open(EP + '/screenshots/chat_only/leak1_claude_q1_no_white_lion.png').convert('RGB')
leakB = Image.open(EP + '/screenshots/chat_only/leak3_claude_q2_long_answer.png').convert('RGB')
sw = 640; la = leakA.resize((sw, int(leakA.height * sw / leakA.width))); lb = leakB.resize((sw, int(leakB.height * sw / leakB.width)))
strip = Image.new('RGB', (sw, (la.height + lb.height) * 3 + 60), (33, 33, 33)); yy = 0
for im in (la, lb, la, lb, la, lb): strip.paste(im, (0, yy)); yy += im.height + 10
bgL = load(FR + '/claude_shock.png').resize((W, H)).filter(ImageFilter.GaussianBlur(10)); sh_ = 860
stL = Image.new('RGBA', (760, 170), (0, 0, 0, 0)); sd = ImageDraw.Draw(stL)
sd.rounded_rectangle([5, 5, 755, 165], radius=18, outline=(230, 20, 40), width=12); fL = F('Poppins-ExtraBold.ttf', 92); twl = sd.textlength('CHAT LEAK!', font=fL)
sd.text(((760 - twl) / 2, 18), 'CHAT LEAK!', font=fL, fill=(230, 20, 40)); stL = stL.rotate(10, expand=True, resample=Image.BICUBIC)
fl = f'{OUT}/S3L'; os.makedirs(fl, exist_ok=True)
for i in range(int(dL * FPS)):
    t = i / FPS; fr = bgL.copy(); d = ImageDraw.Draw(fr)
    k = min(1, t / 0.25); py = int(H + 40 - (H + 40 - 110) * (1 - (1 - k) ** 3)); px = (W - (sw + 40)) // 2
    d.rounded_rectangle([px, py, px + sw + 40, py + sh_ + 60], radius=50, fill=(12, 12, 14), outline=(40, 40, 44), width=6)
    off = int(max(0, t - 0.35) * 560) % max(1, strip.height - sh_)
    fr.paste(strip.crop((0, off, sw, off + sh_)), (px + 20, py + 40))
    if t > 0.6:
        kk = min(1, (t - 0.6) / 0.12); sc = 2.0 - kk; s2 = stL.resize((int(stL.width * sc), int(stL.height * sc)), Image.BILINEAR)
        fr.paste(s2, ((W - s2.width) // 2, 440 - s2.height // 2), s2)
    if 0.6 < t < 0.9: fr = fr.crop((16, 10, W - 16, H - 10)).resize((W, H))
    fr.save(f'{fl}/{i:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{fl}/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S3L.mp4'], check=True)
aud += [(T, MX + '/whoosh_cinematic_fast.mp3', 0.5), (T + 0.35, MX + '/vinyl_stop_scratch.mp3', 0.5), (T + 0.6, MX + '/camera_shutter.mp3', 0.9), (T + 0.62, SFX + '/thud.wav', 0.8), (T + 1.0, MX + '/crowd_laugh.mp3', 0.6)]
segs.append('S3L'); T += dL

# S4 Royal Bhai mic-down reaction
# S4 mic-down removed (Royal 15:30: too quick)

# S5 host line continuous: host_talk -> footpath end card -> Claude callback
host = H4 + '/host_f.wav'; d5 = dur(host); A1 = 1.3; Q = 4.06; CB = 5.2
def capH1(fr, t): caption(fr, [("Aaj ka sawaal...", 'normal', 0)], t, underline=([2], 0.48))
dd = render('S5a', A1, [(FR + '/host_talk.png', 0, 99, 'in')], capH1); segs.append('S5a')
aud += [(T, host, 1.0)]; T5 = T; T += dd
# end card over footpath (frozen at end), JEB KHAALI at 0.15, AB KYA at Q-A1
bdur = CB - A1
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-vf', f'trim=2.58:4.9,setpts=PTS-STARTPTS,{vf},tpad=stop_mode=clone:stop_duration=3,trim=0:{bdur:.3f}', f'{OUT}/S5b_%04d.jpg'], check=True)
fb5 = f'{OUT}/S5b'; os.makedirs(fb5, exist_ok=True)
fJ = F('Poppins-ExtraBold.ttf', 120)
def gradtext(fr, text, f, x, y, c1, c2, stroke=10):
    dd_ = ImageDraw.Draw(fr); bb = dd_.textbbox((x, y), text, font=f, stroke_width=stroke)
    sh = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 10, y + 14), text, font=f, fill=(0, 0, 0, 210), stroke_width=stroke, stroke_fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(8)); fr.paste(sh, (0, 0), sh)
    dd_.text((x, y), text, font=f, fill=(60, 15, 10), stroke_width=stroke, stroke_fill=(60, 15, 10))
    mask = Image.new('L', fr.size, 0); ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    grad = Image.new('RGB', fr.size); gd = ImageDraw.Draw(grad)
    for yy in range(bb[1], bb[3] + 1):
        r = (yy - bb[1]) / max(1, bb[3] - bb[1]); gd.line([(0, yy), (W, yy)], fill=tuple(int(c1[j] + (c2[j] - c1[j]) * r) for j in range(3)))
    fr.paste(grad, (0, 0), mask)
tAB = Q - A1
for i, p in enumerate(sorted(glob.glob(f'{OUT}/S5b_*.jpg'))):
    t = i / FPS; fr = Image.open(p).convert('RGB')
    if t >= 0.15:
        k = min(1, (t - 0.15) / 0.12); gradtext(fr, 'JEB KHAALI.', fJ, 70 + int(-300 * (1 - k)), 150, (255, 255, 255), (235, 225, 210), stroke=8)
    if t >= tAB:
        k = min(1, (t - tAB) / 0.14); sc = 1.5 - 0.5 * k
        gradtext(fr, 'AB KYA?', F('Poppins-ExtraBoldItalic.ttf', int(250 * sc)), 50, 330 - int(60 * (sc - 1)), (255, 214, 150), (245, 120, 60), stroke=12)
    fr.save(f'{fb5}/{i:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{fb5}/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5b.mp4'], check=True)
segs.append('S5b')
aud += [(T, MX + '/trombone_disappoint.mp3', 0.35), (T + tAB, MX + '/impact_big_cinematic.mp3', 0.5)]
T += dur(f'{OUT}/S5b.mp4')
cc = d5 - CB + 0.6
def capH2(fr, t): caption(fr, [("Claude bhai... ek line mein?", 'normal', 0)], t, underline=([2, 3], 1.16))
dd = render('S5c', cc, [(FR + '/claude_skeptical.png', 0, 99, 'punch')], capH2); segs.append('S5c')
aud += [(T, MX + '/whoosh_cinematic_fast.mp3', 0.35), (T + cc - 0.5, MX + '/crowd_laugh.mp3', 0.45)]
T += dd

# ---- assemble video only ----
with open(f'{OUT}/all.txt', 'w') as fh:
    for s in segs: fh.write(f"file '{OUT}/{s}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/all.txt', '-vf', 'fps=30,format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/video.mp4'], check=True)
tot = dur(f'{OUT}/video.mp4')
# ---- one continuous audio timeline ----
inputs = ['-f', 'lavfi', '-t', f'{tot:.3f}', '-i', 'anullsrc=r=48000:cl=stereo', '-i', R + '/production/music/Fluffing_a_Duck.mp3']; fc = ''; lab = []
for k, (t, f, v) in enumerate(aud):
    inputs += ['-i', f]; ms = int(max(0, t) * 1000)
    fc += f'[{k + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}];'; lab.append(f'[s{k}]')
fc += f'[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},volume=0.09,afade=t=in:d=0.4,afade=t=out:st={tot - 0.8:.3f}:d=0.8[m];'
fc += f'[0:a][m]{"".join(lab)}amix=inputs={2 + len(lab)}:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[a]', '-ar', '48000', f'{OUT}/audio.wav'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/video.mp4', '-i', f'{OUT}/audio.wav', '-vf', 'eq=contrast=1.07:saturation=1.14,vignette=PI/5,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-shortest', H4 + '/EP01_hook_v9.mp4'], check=True)
print('DONE', dur(H4 + '/EP01_hook_v9.mp4'))
