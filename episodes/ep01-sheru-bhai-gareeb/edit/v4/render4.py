import subprocess, os, random
from PIL import Image, ImageDraw, ImageFont
random.seed(5)
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'; MX = R + '/production/sfx/mixkit'
FX = R + '/brand/fonts/Poppins-ExtraBold.ttf'; FT = R + '/brand/fonts/PlayfairDisplaySC-Black.ttf'
W, H, FPS = 1920, 1080, 30
MAROON = (90, 10, 28); GOLD = (240, 190, 80); CREAM = (250, 236, 218)
H4 = '/workspace/work/hook4'; OUT = H4 + '/seg'; os.makedirs(OUT, exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def font(p, s): return ImageFont.truetype(p, s)
_c = {}
def load(p):
    if p not in _c: _c[p] = Image.open(p).convert('RGB').resize((int(W * 1.3), int(H * 1.3)), Image.LANCZOS)
    return _c[p]

def caption(img, text, gold_words=(), size=62, y=820, pop=0):
    d = ImageDraw.Draw(img); f = font(FX, size + pop)
    words = text.split(); total = sum(d.textlength(w + ' ', font=f) for w in words)
    x = (W - total) / 2
    for w in words:
        clean = w.strip('.,!?\'"').lower()
        col = GOLD if any(g in clean for g in gold_words) else CREAM
        d.text((x, y), w, font=f, fill=col, stroke_width=3, stroke_fill=(20, 5, 8))
        x += d.textlength(w + ' ', font=f)

def nametag(img, name):
    d = ImageDraw.Draw(img); f = font(FT, 40); tw = d.textlength(name, font=f)
    d.rounded_rectangle([60, 60, 60 + tw + 60, 128], radius=34, fill=MAROON, outline=CREAM, width=4)
    d.text((90, 66), name, font=f, fill=GOLD)

def render(name, d, shots, caps):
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
                age = (t - c0) * FPS; caption(fr, txt, gw, pop=int(max(0, 3 - age) * 4))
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
# S1 Sheru rich -> zero balance
br1 = EP + '/broll/01_sheru_rich_throne.mp4'; br2 = EP + '/broll/02_sheru_fortunes_omni_360p.mp4'
overlay_png('BANK BALANCE: ZERO?', f'{OUT}/zero.png', size=104, y=760)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br1, '-t', '1.25', '-vf', 'trim=0.4:1.65,setpts=PTS-STARTPTS,' + vf, '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/S1a.mp4'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-loop', '1', '-t', '1.5', '-i', f'{OUT}/zero.png', '-filter_complex',
                f"[0:v]trim=2.58:4.08,setpts=PTS-STARTPTS,{vf}[v];[1]format=rgba,scale=w='iw*max(1,min(1.5,1.5-3*(t-0.1)))':h='ih*max(1,min(1.5,1.5-3*(t-0.1)))':eval=frame[z];[v][z]overlay=x='(W-w)/2':y='(H-h)/2':enable='gte(t,0.1)',format=yuv420p",
                '-an', '-c:v', 'libx264', '-crf', '18', '-t', '1.5', f'{OUT}/S1b.mp4'], check=True)
with open(f'{OUT}/s1.txt', 'w') as fh: fh.write(f"file '{OUT}/S1a.mp4'\nfile '{OUT}/S1b.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/s1.txt', '-f', 'lavfi', '-t', '2.75', '-i', 'anullsrc=r=48000:cl=stereo', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ac', '2', '-ar', '48000', '-shortest', f'{OUT}/S1.mp4'], check=True)
ev += [(0.0, MX + '/coins_clinking.mp3', 0.6), (0.05, MX + '/lion_roar.mp3', 0.4), (1.2, MX + '/vinyl_stop_scratch.mp3', 0.5), (1.35, MX + '/impact_whoosh_deep.mp3', 0.5), (1.6, MX + '/trombone_disappoint.mp3', 0.45)]
segs.append('S1'); T += dur(f'{OUT}/S1.mp4')

# S2 Claude trimmed (real words)
cla = H4 + '/cla_f.wav'; d2 = dur(cla); cut = d2 * 0.42
shots = [(FR + '/claude_skeptical.png', 0, d2 - 1.0, 'in', 'CLAUDE'), (FR + '/chatgpt_shock.png', d2 - 1.0, d2 + 0.2, 'punch', 'CHATGPT')]
caps = [("Tumse ek line ka sawaal poocho...", 0, cut, ()), ("...to tum poora PowerPoint bhej dete ho!", cut, d2 + 0.2, ('powerpoint',))]
enc(render('S2', d2 + 0.2, shots, caps), cla, f'{OUT}/S2.mp4', d2 + 0.2)
ev += [(T - 0.15, MX + '/whoosh_cinematic_fast.mp3', 0.45), (T + d2 - 1.0, MX + '/gasp_cartoon_surprise.mp3', 0.7)]
segs.append('S2'); T += d2 + 0.2

# S3 ChatGPT trimmed + Claude silent reaction
gpt = H4 + '/gpt_f.wav'; d3 = dur(gpt); pl = d3 - 2.3
shots = [(FR + '/chatgpt_talk.png', 0, pl, 'in', 'CHATGPT'), (FR + '/chatgpt_smug.png', pl, d3, 'punch', 'CHATGPT'), (FR + '/claude_shock.png', d3, d3 + 0.7, 'still', 'CLAUDE')]
c1 = pl * 0.5
caps = [("...tum toh ek jawab dene se pehle", 0, c1, ()), ("itni permission maangte ho ke lagta hai...", c1, pl, ('permission',)), ("AI nahi, SARKARI DAFTAR ho!", pl, d3, ('sarkari', 'daftar'))]
enc(render('S3', d3 + 0.7, shots, caps), gpt, f'{OUT}/S3.mp4', d3 + 0.7)
ev += [(T - 0.1, MX + '/pop_click.mp3', 0.45), (T + pl, MX + '/impact_whoosh_deep.mp3', 0.5), (T + d3, MX + '/crowd_laugh.mp3', 0.6)]
segs.append('S3'); T += d3 + 0.7

# S4 Royal Bhai mic-down reaction
enc(render('S4', 1.3, [(FR + '/host_mic_down_look.png', 0, 1.3, 'in', 'ROYAL BHAI')], []), None, f'{OUT}/S4.mp4', 1.3)
ev += [(T, MX + '/whoosh_fast_transition.mp3', 0.3)]
segs.append('S4'); T += 1.3

# S5 Royal Bhai question over mandi + title + callback on Claude
host = H4 + '/host_f.wav'; d5 = dur(host); q = d5 * 0.66
overlay_png('SHERU BHAI GAREEB?', f'{OUT}/title.png', size=120, y=380)
a = 1.3
render('S5a', a, [(FR + '/host_talk.png', 0, a, 'in', 'ROYAL BHAI')], [("Aaj ka sawaal:", 0, a, ('sawaal',))])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/S5a/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5a.mp4'], check=True)
b = q - a
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', br2, '-loop', '1', '-t', f'{b:.3f}', '-i', f'{OUT}/title.png', '-filter_complex',
                f"[0:v]trim=2.58:{2.58 + b:.3f},setpts=PTS-STARTPTS,{vf}[v];[1]format=rgba,scale=w='iw*max(1,min(1.5,1.5-3*(t-{b - 1.2:.3f})))':h='ih*max(1,min(1.5,1.5-3*(t-{b - 1.2:.3f})))':eval=frame[z];[v][z]overlay=x='(W-w)/2':y='(H-h)/2':enable='gte(t,{b - 1.2:.3f})',format=yuv420p",
                '-an', '-c:v', 'libx264', '-crf', '18', '-t', f'{b:.3f}', f'{OUT}/S5b.mp4'], check=True)
cc = d5 - q + 0.5
render('S5c', cc, [(FR + '/claude_skeptical.png', 0, cc, 'punch', 'CLAUDE')], [("Claude bhai... ek line mein?", 0, cc, ('ek', 'line'))])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '30', '-i', f'{OUT}/S5c/%04d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', f'{OUT}/S5c.mp4'], check=True)
with open(f'{OUT}/s5.txt', 'w') as fh:
    for p in ['S5a', 'S5b', 'S5c']: fh.write(f"file '{OUT}/{p}.mp4'\n")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/s5.txt', '-i', host, '-map', '0:v', '-map', '1:a', '-af', 'apad', '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-ar', '48000', '-ac', '2', '-shortest', f'{OUT}/S5.mp4'], check=True)
ev += [(T + a, MX + '/whoosh_fast_transition.mp3', 0.35), (T + q - 1.2, MX + '/impact_big_cinematic.mp3', 0.45), (T + q, MX + '/whoosh_cinematic_fast.mp3', 0.4), (T + d5 + 0.1, MX + '/buzzer_wrong.mp3', 0.25)]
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
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inputs + ['-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', H4 + '/EP01_hook_v4.mp4'], check=True)
print('DONE', dur(H4 + '/EP01_hook_v4.mp4'))
