import subprocess, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
random.seed(3)
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'
SFX = R + '/production/sfx'; MX = SFX + '/mixkit'
FONT_X = R + '/brand/fonts/Poppins-ExtraBold.ttf'; FONT_T = R + '/brand/fonts/PlayfairDisplaySC-Black.ttf'
W, H, FPS = 1920, 1080, 30
MAROON = (90, 10, 28); GOLD = (232, 184, 90); CREAM = (250, 232, 214)
OUT = '/workspace/work/hook/seg3'; os.makedirs(OUT, exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def font(p, s): return ImageFont.truetype(p, s)
_cache = {}
def load(name, zmax=1.3):
    if name not in _cache:
        im = Image.open(name).convert('RGB').resize((int(W * zmax), int(H * zmax)), Image.LANCZOS)
        _cache[name] = im
    return _cache[name]
def wrap(d, text, f, maxw):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def caption(img, text, size=58, color=(255, 255, 255), y=900):
    d = ImageDraw.Draw(img); f = font(FONT_X, size)
    lines = wrap(d, text, f, 1650); lh = int(size * 1.28); y0 = y - (len(lines) - 1) * lh // 2
    for i, l in enumerate(lines):
        tw = d.textlength(l, font=f)
        d.text(((W - tw) / 2, y0 + i * lh), l, font=f, fill=color, stroke_width=7, stroke_fill=(0, 0, 0))
def nametag(img, name):
    d = ImageDraw.Draw(img); f = font(FONT_T, 40); tw = d.textlength(name, font=f)
    d.rounded_rectangle([60, 60, 60 + tw + 60, 128], radius=34, fill=MAROON, outline=CREAM, width=4)
    d.text((90, 66), name, font=f, fill=GOLD)
def chunks(text, n):
    w = text.split(); k = math.ceil(len(w) / n); return [' '.join(w[i:i + k]) for i in range(0, len(w), k)]

def render_line(name, d, shots, caps, hot_last=False):
    """shots: list of (img, t0, t1, mode, tag) mode in 'in','out','punch','pan'"""
    n = int(round(d * FPS)); folder = f'{OUT}/{name}'; os.makedirs(folder, exist_ok=True)
    for i in range(n):
        t = i / FPS
        img, t0, t1, mode, tag = next(s for s in shots if s[1] <= t < s[2] or s is shots[-1])
        p = (t - t0) / max(0.01, t1 - t0); p = min(1, max(0, p))
        big = load(img); zmax = 1.3; sx = sy = 0
        if mode == 'in': z = 1.0 + 0.08 * p
        elif mode == 'out': z = 1.10 - 0.08 * p
        elif mode == 'punch':
            k = min(1, (t - t0) / 0.18); z = 1.0 + 0.22 * k
            if t - t0 < 0.35: sx, sy = random.randint(-16, 16), random.randint(-10, 10)
        else: z = 1.04
        cw, ch = int(W * zmax / z), int(H * zmax / z)
        cx = (big.width - cw) // 2 + sx; cy = (big.height - ch) // 2 + sy
        if mode == 'pan': cx = int((big.width - cw) * (0.35 + 0.3 * p))
        cx = max(0, min(big.width - cw, cx)); cy = max(0, min(big.height - ch, cy))
        fr = big.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)
        if tag: nametag(fr, tag)
        if caps:
            ci = min(len(caps) - 1, int(t / d * len(caps))); cstart = ci * d / len(caps); age = (t - cstart) * FPS
            size = 58 + int(max(0, 4 - age) * 5)
            col = (255, 214, 90) if (hot_last and ci == len(caps) - 1) else (255, 255, 255)
            caption(fr, caps[ci], size=size, color=col)
        if i in (0,) and name != 'B': pass
        fr.save(f'{folder}/{i:04d}.jpg', quality=90)
    return folder

def enc(folder, audio, out, d):
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', f'{folder}/%04d.jpg']
    cmd += (['-i', audio] if audio else ['-f', 'lavfi', '-t', str(d), '-i', 'anullsrc=r=48000:cl=stereo'])
    cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-t', f'{d:.3f}', out]
    subprocess.run(cmd, check=True)

sfx_events = []  # (time, file, volume)
segs = []; T = 0.0

# A — leaked chat (reuse v2 frames A)
subprocess.run(['cp', '/workspace/work/hook/seg/A.mp4', f'{OUT}/A.mp4'], check=True)
dA = dur(f'{OUT}/A.mp4'); segs.append('A')
sfx_events += [(0.18, MX + '/camera_shutter.mp3', 0.9), (0.36, MX + '/impact_whoosh_deep.mp3', 0.55)]
T += dA

# B — Claude jab
cla = '/workspace/work/hook/cla_f.wav'; dB = dur(cla)
claT = "Tumse ek line ka sawaal poocho to tum bullet points, headings aur 'Great question!' ke saath poora PowerPoint bhej dete ho."
shotsB = [(EP + '/frames/studio_wide_3_seated.png', 0, 1.3, 'in', ''),
          (FR + '/claude_skeptical.png', 1.3, dB - 1.6, 'in', 'CLAUDE'),
          (FR + '/chatgpt_shock.png', dB - 1.6, dB, 'punch', 'CHATGPT')]
enc(render_line('B', dB, shotsB, chunks(claT, 3)), cla, f'{OUT}/B.mp4', dB); segs.append('B')
sfx_events += [(T - 0.2, MX + '/whoosh_cinematic_fast.mp3', 0.5), (T + 1.25, MX + '/whoosh_fast_transition.mp3', 0.35), (T + dB - 1.6, MX + '/gasp_cartoon_surprise.mp3', 0.7)]
T += dB

# C — ChatGPT comeback
gpt = '/workspace/work/hook/gpt_f.wav'; dC = dur(gpt)
gptT = "Claude bhai, kam az kam main PowerPoint toh bhejta hoon, tum toh ek jawab dene se pehle itni permission maangte ho ke lagta hai AI nahi, sarkari daftar ho!"
shotsC = [(FR + '/chatgpt_talk.png', 0, 4.2, 'in', 'CHATGPT'),
          (FR + '/claude_shock.png', 4.2, 6.4, 'out', 'CLAUDE'),
          (FR + '/chatgpt_smug.png', 6.4, dC, 'punch', 'CHATGPT')]
enc(render_line('C', dC, shotsC, chunks(gptT, 4), hot_last=True), gpt, f'{OUT}/C.mp4', dC); segs.append('C')
sfx_events += [(T - 0.15, MX + '/pop_click.mp3', 0.5), (T + 4.2, MX + '/whoosh_fast_transition.mp3', 0.35), (T + 6.4, MX + '/impact_whoosh_deep.mp3', 0.45), (T + dC - 0.3, MX + '/crowd_laugh.mp3', 0.55)]
T += dC

# D — meme Gajab beizzati (from v2)
subprocess.run(['cp', '/workspace/work/hook/seg/D.mp4', f'{OUT}/D.mp4'], check=True)
dD = dur(f'{OUT}/D.mp4'); segs.append('D')
sfx_events += [(T - 0.1, MX + '/vinyl_stop_scratch.mp3', 0.45)]
T += dD

# E — Royal Bhai + Sheru B-roll + title
host = '/workspace/work/hook/host_f.wav'; dE = dur(host)
hostT = "Aur ye jhagda shuru hua ek sher ki gareebi se! Aaj ka sawal: agar Sheru Bhai ek din gareeb ho jaye... to kya hoga?"
c = chunks(hostT, 3); e1 = 2.7
enc(render_line('E1', e1, [(FR + '/host_talk.png', 0, e1, 'in', 'ROYAL BHAI')], [c[0]]), None, f'{OUT}/E1v.mp4', e1)
rest = dE - e1 + 0.6; t1 = rest * 0.42; t2 = rest - t1 - 0.6
def cap_png(text, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); caption(im, text); im.save(path)
cap_png(c[1], f'{OUT}/cap1.png'); cap_png(c[2], f'{OUT}/cap2.png')
title = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(title); tf = font(FONT_T, 124); txt = 'SHERU BHAI GAREEB?'
tw = td.textlength(txt, font=tf)
td.rounded_rectangle([(W - tw) / 2 - 60, 380, (W + tw) / 2 + 60, 565], radius=40, fill=MAROON + (240,), outline=CREAM, width=6)
td.text(((W - tw) / 2, 395), txt, font=tf, fill=GOLD); title.save(f'{OUT}/title.png')
vf = 'scale=1920:1080:flags=lanczos,unsharp=5:5:0.8,fps=30,format=yuv420p'
br1 = EP + '/broll/01_sheru_rich_throne.mp4'; br2 = EP + '/broll/02_sheru_fortunes_omni_360p.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br1, '-i', f'{OUT}/cap1.png', '-filter_complex', f'[0:v]trim=0.3:{0.3 + t1:.3f},setpts=PTS-STARTPTS,{vf}[v];[v][1]overlay,format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/E2v.mp4'], check=True)
# title slam: scale from 1.6 to 1.0 over 0.2s
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-i', f'{OUT}/cap2.png', '-loop', '1', '-t', f'{t2 + 0.6:.3f}', '-i', f'{OUT}/title.png', '-filter_complex',
                f"[0:v]trim=2.55:{2.55 + t2 + 0.6:.3f},setpts=PTS-STARTPTS,{vf}[v];[v][1]overlay=enable='lt(t,{t2:.3f})'[v2];"
                f"[2]format=rgba,scale=w='iw*max(1,min(1.6,1.6-3*(t-{t2:.3f})))':h='ih*max(1,min(1.6,1.6-3*(t-{t2:.3f})))':eval=frame[tt];"
                f"[v2][tt]overlay=x='(W-w)/2':y='(H-h)/2':enable='gte(t,{t2:.3f})':shortest=1,format=yuv420p", '-an', '-c:v', 'libx264', '-crf', '18', '-t', f'{t2 + 0.6:.3f}', f'{OUT}/E3v.mp4'], check=True)
with open(f'{OUT}/E.txt', 'w') as fh:
    for p in ['E1v', 'E2v', 'E3v']: fh.write(f"file '{OUT}/{p}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/E.txt', '-c', 'copy', f'{OUT}/Ev.mp4'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{OUT}/Ev.mp4', '-i', host, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-af', 'apad', '-shortest', f'{OUT}/E.mp4'], check=True)
segs.append('E')
sfx_events += [(T - 0.2, MX + '/whoosh_cinematic_fast.mp3', 0.5), (T + e1 - 0.05, MX + '/lion_roar.mp3', 0.45), (T + e1 + 0.2, MX + '/coins_clinking.mp3', 0.5),
               (T + e1 + t1 - 0.1, MX + '/trombone_disappoint.mp3', 0.45), (T + e1 + t1 + t2 - 0.05, MX + '/impact_big_cinematic.mp3', 0.5)]
T += dur(f'{OUT}/E.mp4')

with open(f'{OUT}/all.txt', 'w') as fh:
    for s in segs: fh.write(f"file '{OUT}/{s}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/all.txt', '-vf', 'fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', f'{OUT}/raw.mp4'], check=True)
tot = dur(f'{OUT}/raw.mp4')
mus = R + '/production/music/Fluffing_a_Duck.mp3'
inputs = ['-i', f'{OUT}/raw.mp4', '-i', mus]; fc = ''; labels = []
for k, (t, f, v) in enumerate(sfx_events):
    inputs += ['-i', f]; ms = int(max(0, t) * 1000)
    fc += f'[{k + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}];'; labels.append(f'[s{k}]')
fc += f'[1:a]aresample=48000,atrim=0:{tot:.3f},volume=0.10,afade=t=in:d=0.6,afade=t=out:st={tot - 1.0:.3f}:d=1.0[m];'
fc += f'[0:a][m]{"".join(labels)}amix=inputs={2 + len(labels)}:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[a];'
fc += '[0:v]eq=contrast=1.07:saturation=1.14,vignette=PI/5,format=yuv420p[v]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '/workspace/work/hook/EP01_hook_v3.mp4'], check=True)
print('DONE', dur('/workspace/work/hook/EP01_hook_v3.mp4'))
