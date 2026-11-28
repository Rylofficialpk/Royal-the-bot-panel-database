# Render EP01 full video frames from plan.json. Usage: python3 render_full.py prep | frames A B (seconds) | final
import json, os, sys, subprocess, random, re, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'; FD = R + '/brand/fonts/'
W, H, FPS = 1920, 1080, 30
V = '/workspace/work/ep01video'; SRCD = V + '/src'; OUTD = V + '/frames'
P = json.load(open(V + '/plan.json')); TOT = P['total']; HOOK = P['hook']
CREAM = (250, 236, 218); OUTL = (55, 14, 14)
MASK_PANEL = R + '/production/captions/mask_meme.png'
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def F(n, s): return ImageFont.truetype(FD + n, s)
def key(sh): return re.sub(r'[^A-Za-z0-9]', '_', os.path.basename(sh['src'])) + f"_{sh['off']:.2f}_{sh['a']:.2f}"

def prep():
    os.makedirs(SRCD, exist_ok=True)
    studio_bg = V + '/studio_blur.png'
    Image.open(FR + '/studio_wide_3_seated.png').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.85)).save(studio_bg)
    for sh in P['shots']:
        if sh['kind'] not in ('vid', 'clip'): continue
        d = sh['b'] - sh['a']; k = key(sh); od = f'{SRCD}/{k}'
        if os.path.isdir(od) and len(os.listdir(od)) >= int(d * FPS) - 1: continue
        os.makedirs(od, exist_ok=True); src = sh['src']; off = sh.get('off', 0)
        # content box
        o = subprocess.run(['ffmpeg', '-hide_banner', '-ss', str(off + 0.3), '-i', src, '-vf', 'cropdetect=24:2:0', '-frames:v', '6', '-f', 'null', '-'], capture_output=True, text=True).stderr
        m = re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)', o)
        cw, ch, cx, cy = map(int, m[-1]) if m else (0, 0, 0, 0)
        info = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', src]).decode().strip().split(',')
        sw, shh = int(info[0]), int(info[1])
        if cw < 50 or '13_tumse' in src or 'kya_haal' in src or 'broll_stock' in src or '/broll/' in src: cw, ch, cx, cy = sw, shh, 0, 0
        loop = ['-stream_loop', '-1']
        crop = f'crop={cw}:{ch}:{cx}:{cy}'
        if 'sheru_song_studio' in src:   # already composed on studio
            vf = f'scale={W}:{H}'
            cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + loop + ['-ss', str(off), '-i', src, '-t', f'{d:.3f}', '-vf', f'fps={FPS},{vf}', '-q:v', '3', f'{od}/%05d.jpg']
        elif cw / ch >= 1.3:
            vf = f'{crop},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5'
            cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + loop + ['-ss', str(off), '-i', src, '-t', f'{d:.3f}', '-vf', f'fps={FPS},{vf}', '-q:v', '3', f'{od}/%05d.jpg']
        else:
            ph = 920; pw = int(ph * cw / ch) // 2 * 2
            fc = (f"[0:v]fps={FPS},{crop},scale={pw}:{ph}:flags=lanczos,format=rgba[m0];[2:v]format=gray,scale={pw}:{ph}[mk];[m0][mk]alphamerge[m];"
                  f"[1:v]scale={W}:{H},fps={FPS}[bg];[bg][m]overlay=(W-w)/2:(H-h)/2:shortest=1")
            cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + loop + ['-ss', str(off), '-i', src, '-loop', '1', '-i', studio_bg, '-loop', '1', '-i', MASK_PANEL,
                   '-t', f'{d:.3f}', '-filter_complex', fc, '-q:v', '3', f'{od}/%05d.jpg']
        subprocess.run(cmd, check=True)
        for pat, boxes in BLUR.items():
            if pat in src:
                for fp in glob.glob(od + '/*.jpg'):
                    im = Image.open(fp).convert('RGB')
                    for bx in boxes: im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(28)), bx[:2])
                    im.save(fp, quality=88)
    print('prep done')
BLUR = {'06_bahut_tez': [(0, 250, 560, 750), (1000, 0, 1650, 140)], '09_lekin_ek_second': [(900, 0, 1500, 300), (0, 0, 220, 260)], 'NC_00m04s_judges': [(0, 760, 1920, 1080)]}

# ---------- drawing helpers (Royal's caption sheet) ----------
_ic = {}
def load(p):
    if p not in _ic:
        im = Image.open(p).convert('RGB'); _ic[p] = im.resize((int(W * 1.25), int(H * 1.25)), Image.LANCZOS)
    return _ic[p]
def frame_img(src, mode, p, tt, seed):
    big = load(src); sx = sy = 0
    if mode == 'in': z = 1.02 + 0.06 * p
    elif mode == 'out': z = 1.09 - 0.07 * p
    elif mode == 'punch':
        z = 1.0 + 0.18 * min(1, tt / 0.15)
        if tt < 0.3: rr = random.Random(int(tt * 100) + seed); sx, sy = rr.randint(-12, 12), rr.randint(-8, 8)
    else: z = 1.04
    cw, ch = int(W * 1.25 / z), int(H * 1.25 / z)
    cx = max(0, min(big.width - cw, (big.width - cw) // 2 + sx)); cy = max(0, min(big.height - ch, (big.height - ch) // 2 + sy))
    return big.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)

CAP = 78; CY = 980
_layer = {}
def shadow_text(img, xy, text, f, fill):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), text, font=f, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(5)); img.alpha_composite(sh)
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill + (255,), stroke_width=3, stroke_fill=OUTL + (255,))
def w_slide(word, f, age):
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(word, font=f); hgt = int(f.size * 1.35)
    wdt = int(tw + f.size * 1.6); im = Image.new('RGBA', (wdt + 20, hgt + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 6, wdt + 10, hgt + 6], radius=10, fill=(200, 86, 52), outline=(120, 40, 20), width=5)
    d.rectangle([14, 10, wdt + 6, 22], fill=(225, 120, 80))
    cx, cy, r = 10 + int(f.size * 0.55), 6 + hgt // 2 - 8, int(f.size * 0.26)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CREAM); d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, 0, fill=(200, 86, 52))
    for k in range(3): d.line([cx - r, cy + r + 10 + k * 8, cx + r, cy + r + 10 + k * 8], fill=CREAM, width=3)
    d.text((10 + int(f.size * 1.15), 6 + (hgt - f.size * 1.2) / 2), word, font=f, fill=(255, 245, 232))
    d.line([wdt // 2 + 10, hgt + 6, wdt // 2 + 10, hgt + 22], fill=(180, 140, 80), width=3); d.ellipse([wdt // 2 + 4, hgt + 20, wdt // 2 + 16, hgt + 32], outline=(180, 140, 80), width=3)
    k = min(1, age / 0.15)
    return (im.resize((max(1, int(im.width * max(0.05, k))), im.height)) if k < 1 else im), im.width
def w_form(word, f, age):
    d0 = ImageDraw.Draw(Image.new('RGB', (4, 4))); tw = d0.textlength(word, font=f); hgt = int(f.size * 1.3)
    wdt = int(tw + f.size * 1.7); im = Image.new('RGBA', (wdt + 20, hgt + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([10, 6, wdt + 10, hgt + 6], fill=(248, 238, 214), outline=(90, 40, 30), width=4)
    d.line([18, 14, 58, 14], fill=(150, 110, 80), width=2)
    d.text((26, 6 + (hgt - f.size * 1.2) / 2), word, font=f, fill=(80, 20, 15))
    bx = wdt - int(f.size * 0.85); by = 6 + hgt // 2 - int(f.size * 0.3); bs = int(f.size * 0.6)
    d.rectangle([bx, by, bx + bs, by + bs], outline=(80, 20, 15), width=4)
    k = min(1, age / 0.12); s = 0.6 + 0.4 * k
    return (im.resize((int(im.width * s), int(im.height * s))) if k < 1 else im), im.width
def stamp_plate(text, size=124):
    f = F('Anton-Regular.ttf', size); tw = ImageDraw.Draw(Image.new('RGB', (4, 4))).textlength(text, font=f)
    pw, ph = int(tw + 100), int(size * 1.45); pl = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    for yy in range(10, ph + 10):
        r = (yy - 10) / ph; d.line([(10, yy), (pw + 10, yy)], fill=(int(250 - 30 * r), int(206 - 40 * r), int(110 - 40 * r), 255))
    d.rounded_rectangle([10, 10, pw + 10, ph + 10], radius=16, outline=(110, 55, 20, 255), width=9)
    rnd = random.Random(9)
    for _ in range(1400): d.point((rnd.randint(12, pw + 8), rnd.randint(12, ph + 8)), fill=(150, 90, 40, rnd.randint(30, 110)))
    d.text((60, 10 + (ph - size * 1.22) / 2), text, font=f, fill=(95, 20, 14, 255))
    return pl.rotate(-3, expand=True, resample=Image.BICUBIC)
PLATE = None
def caption_layer(o, t):
    """returns RGBA layer for caption overlay o at time t"""
    ph = None
    for p in o['phrases']:
        if p['a'] <= t + 0.05 and (p['b'] is None or t < p['b']): ph = p
    if ph is None: ph = o['phrases'][0]
    f = F('Poppins-Bold.ttf', CAP)
    act = []   # (word_index, kind, age)
    for s in o['specials']:
        if s['k'] in ph['idx'] and t >= s['t'] and s['kind'] in ('slide', 'form'): act.append((s['k'], s['kind'], t - s['t']))
    animating = any(a < 0.2 for _, _, a in act)
    uline = (o['sp'] == 'R')
    ul_age = t - ph['a']
    ck = (o['id'], ph['a'], tuple((k, kd) for k, kd, a in act), min(10, int(ul_age / 0.034)) if uline and ul_age < 0.4 else -1)
    if not animating and ck in _layer: return _layer[ck]
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d0 = ImageDraw.Draw(img)
    items = []
    amap = {k: (kd, a) for k, kd, a in act}
    for k, w in zip(ph['idx'], ph['words']):
        if k in amap:
            kd, a = amap[k]; wd = re.sub(r'[^\w]', '', w) or w
            im, fw = (w_slide if kd == 'slide' else w_form)(wd, f, a); items.append(('im', im, fw, k))
        else: items.append(('w', w, d0.textlength(w, font=f), k))
    sp = d0.textlength(' ', font=f)
    lines = [[]]; cw = 0
    for it in items:
        if cw + it[2] > 1750 and lines[-1]: lines.append([]); cw = 0
        lines[-1].append(it); cw += it[2] + sp
    lh = int(CAP * 1.4); y0 = CY - (len(lines) - 1) * lh
    # Royal: copper underline under the longest word of the phrase
    ul_k = max(ph['idx'], key=lambda k: len(ph['words'][ph['idx'].index(k)])) if uline else None
    for li, ln in enumerate(lines):
        tot = sum(it[2] for it in ln) + sp * (len(ln) - 1); x = (W - tot) / 2; yy = y0 + li * lh
        for it in ln:
            if it[0] == 'w':
                shadow_text(img, (x, yy), it[1], f, CREAM)
                if it[3] == ul_k and ul_age > 0.1:
                    kk = min(1, (ul_age - 0.1) / 0.3); x1 = x + it[2] * kk; dd = ImageDraw.Draw(img)
                    dd.line([x - 6, yy + CAP * 1.3, x1 + 6, yy + CAP * 1.3], fill=(206, 128, 70, 255), width=8)
                    if kk >= 1:
                        cx = (x + x1) / 2; cy0 = yy + CAP * 1.3 + 12
                        for r in (14, 26, 38): dd.arc([cx - r, cy0 - r // 2, cx + r, cy0 + r], 20, 160, fill=(206, 128, 70, 255), width=4)
            else:
                im = it[1]; img.alpha_composite(im, (int(x + (it[2] - im.width) / 2), int(yy - 12)))
            x += it[2] + sp
    if not animating: _layer[ck] = img
    if len(_layer) > 60: _layer.pop(next(iter(_layer)))
    return img

def stamp_text_img(text, color=(230, 20, 40)):
    f = F('Poppins-ExtraBold.ttf', 90); tw = ImageDraw.Draw(Image.new('RGB', (4, 4))).textlength(text, font=f)
    im = Image.new('RGBA', (int(tw + 80), 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 5, im.width - 5, 155], radius=18, outline=color, width=12); d.text((40, 18), text, font=f, fill=color)
    return im.rotate(8, expand=True, resample=Image.BICUBIC)
_cache = {}
def cached(k, fn):
    if k not in _cache: _cache[k] = fn()
    return _cache[k]
def phone_frame(bg, img_path, t, stamp):
    sw, sh_ = 640, 860
    def strip_():
        im = Image.open(img_path).convert('RGB'); im = im.resize((sw, int(im.height * sw / im.width)))
        st = Image.new('RGB', (sw, im.height * 2 + 20), (33, 33, 33)); st.paste(im, (0, 0)); st.paste(im, (0, im.height + 20)); return st
    strip = cached('strip' + img_path, strip_)
    fr = bg.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(fr)
    k = min(1, t / 0.25); py = int(H + 40 - (H + 40 - 110) * (1 - (1 - k) ** 3)); px = (W - (sw + 40)) // 2
    d.rounded_rectangle([px, py, px + sw + 40, py + sh_ + 60], radius=50, fill=(12, 12, 14), outline=(40, 40, 44), width=6)
    span = max(1, strip.height // 2 - sh_)
    off = int(min(span, max(0, t - 0.4) * 300))
    fr.paste(strip.crop((0, off, sw, off + sh_)), (px + 20, py + 40))
    if t > 0.6:
        sti = cached('st' + stamp, lambda: stamp_text_img(stamp))
        kk = min(1, (t - 0.6) / 0.12); sc = 2.0 - kk; s2 = sti.resize((int(sti.width * sc), int(sti.height * sc)), Image.BILINEAR)
        fr.paste(s2, ((W - s2.width) // 2, 440 - s2.height // 2), s2)
    if 0.6 < t < 0.85: fr = fr.crop((16, 10, W - 16, H - 10)).resize((W, H))
    return fr
GR = R + '/production/graphics/'
LEAKCARD = {1: 'leak1_sheru_kaun_hai', 2: 'leak2_jhoot_pakda_gaya', 3: 'leak3_chat_ka_doosra_rukh', 4: 'leak4_winner_kaun', 5: 'leak5_rematch_loading'}
def graphic(name, t, shake=True):
    im = cached('g' + name, lambda: Image.open(GR + name + '.png').convert('RGB').resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS))
    z = 1.12 - 0.1 * min(1, t / 0.2) if shake else 1.04
    cw, ch = int(W * 1.12 / z), int(H * 1.12 / z); sx = sy = 0
    if shake and 0.18 < t < 0.4: rr = random.Random(int(t * 100)); sx, sy = rr.randint(-14, 14), rr.randint(-9, 9)
    cx = max(0, min(im.width - cw, (im.width - cw) // 2 + sx)); cy = max(0, min(im.height - ch, (im.height - ch) // 2 + sy))
    return im.crop((cx, cy, cx + cw, cy + ch)).resize((W, H), Image.BILINEAR)
def skip_card(o, t):
    d = o['b'] - o['a']; press = 0.5 if o.get('card') else 0.0
    if t < press: return graphic(o['card'], t, shake=False)
    return graphic('skip_skipped', t - press, shake=True)
def skip_frame(t):
    fr = frame_img(FR + '/claude_talk.png', 'in', t / 1.2, t, 3)
    btn = cached('skip', lambda: _skipbtn())
    sc = 1.3 - 0.3 * min(1, t / 0.12) if t < 0.5 else (0.9 if 0.5 <= t < 0.62 else 1.0)
    b2 = btn.resize((int(btn.width * sc), int(btn.height * sc)), Image.BILINEAR)
    fr.paste(b2, ((W - b2.width) // 2, 520 - b2.height // 2), b2)
    if t > 0.55:   # fast-forward streaks
        d = ImageDraw.Draw(fr)
        for k in range(14):
            y = random.Random(k).randint(0, H); d.line([0, y, W, y], fill=(255, 255, 255), width=2)
    return fr
def _skipbtn():
    f = F('Poppins-ExtraBold.ttf', 110); im = Image.new('RGBA', (620, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 610, 220], radius=110, fill=(200, 20, 35), outline=(120, 0, 10), width=10)
    d.polygon([(70, 70), (130, 115), (70, 160)], fill=(255, 255, 255)); d.polygon([(130, 70), (190, 115), (130, 160)], fill=(255, 255, 255))
    d.text((230, 40), 'SKIP', font=f, fill=(255, 255, 255)); return im
def score_layer(a, b, t):
    def mk():
        im = Image.new('RGBA', (980, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 979, 169], radius=85, fill=(90, 10, 28, 235), outline=(232, 184, 90, 255), width=6)
        f1 = F('PlayfairDisplaySC-Black.ttf', 58); f2 = F('Anton-Regular.ttf', 96)
        d.text((60, 48), 'CHATGPT', font=f1, fill=(250, 232, 214)); tw = d.textlength('CLAUDE', font=f1); d.text((920 - tw, 48), 'CLAUDE', font=f1, fill=(250, 232, 214))
        s = f'{a}  –  {b}'; tw = d.textlength(s, font=f2); d.text(((980 - tw) / 2, 22), s, font=f2, fill=(232, 184, 90)); return im
    return cached(f'score{a}{b}', mk)
def sting_frame(t):
    ban = cached('banner', lambda: Image.open(R + '/brand/final/banner_youtube_2560x1440.png').convert('RGB').resize((W, H), Image.LANCZOS))
    z = 2.3 - 0.4 * min(1, t / 3.2); cw, ch = int(W / z), int(H / z)
    fr = ban.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H))
    if t > 3.2: fr = Image.blend(fr, Image.new('RGB', (W, H)), min(1, (t - 3.2) / 0.4))
    return fr
def disclaimer_frame(t):
    bg = cached('studioblur', lambda: Image.open(V + '/studio_blur.png').convert('RGB')).copy(); d = ImageDraw.Draw(bg)
    f = F('Poppins-SemiBold.ttf', 56)
    txt = ['Sab AI jawab asli chats se liye gaye hain.', 'Sirf comedy aur entertainment ke liye.', 'Sheru Bhai ek fictional internet character hai.']
    for n, s in enumerate(txt):
        tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 400 + n * 90), s, font=f, fill=CREAM, stroke_width=2, stroke_fill=OUTL)
    if t < 0.3: bg = Image.blend(Image.new('RGB', (W, H)), bg, t / 0.3)
    return bg
def call_frame(t):
    bg = cached('studioblur', lambda: Image.open(V + '/studio_blur.png').convert('RGB')).copy()
    def ph():
        im = Image.new('RGBA', (560, 900), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 559, 899], radius=60, fill=(18, 18, 22, 255), outline=(40, 40, 44, 255), width=6)
        av = Image.open(EP + '/broll/sheru_reference.jpg').convert('RGB'); s = min(av.size); av = av.crop(((av.width - s) // 2, 0, (av.width + s) // 2, s)).resize((300, 300))
        m = Image.new('L', (300, 300), 0); ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255); im.paste(av, (130, 160), m)
        f = F('Poppins-Bold.ttf', 58); tw = d.textlength('Sheru Bhai', font=f); d.text(((560 - tw) / 2, 500), 'Sheru Bhai', font=f, fill=(255, 255, 255))
        d.ellipse([90, 700, 210, 820], fill=(220, 40, 40)); d.ellipse([350, 700, 470, 820], fill=(40, 190, 80)); return im
    p = cached('callphone', ph); a = random.Random(int(t * 20)).randint(-4, 4) if (t % 0.6) < 0.3 else 0
    pr = p.rotate(a, expand=True, resample=Image.BICUBIC); bg.paste(pr, ((W - pr.width) // 2, (H - pr.height) // 2), pr)
    return bg

# ---------- frame compose ----------
def shot_at(t):
    top = [s for s in P['shots'] if s.get('top') and s['a'] <= t < s['b']]
    if top: return top[-1]
    cand = [s for s in P['shots'] if not s.get('top') and s['a'] <= t < s['b']]
    return cand[-1] if cand else None
def base(t):
    s = shot_at(t)
    if s is None: return Image.new('RGB', (W, H))
    if s['kind'] == 'img':
        d = max(0.01, s['b'] - s['a']); return frame_img(s['src'], s.get('mode', 'in'), (t - s['a']) / d, t - s['a'], int(s['a']))
    od = f'{SRCD}/{key(s)}'; n = int((t - s['a']) * FPS) + 1
    fs = f'{od}/{n:05d}.jpg'
    if not os.path.exists(fs):
        al = sorted(glob.glob(od + '/*.jpg')); fs = al[min(len(al) - 1, max(0, n - 1))] if al else None
    return Image.open(fs).convert('RGB') if fs else Image.new('RGB', (W, H))
def compose(t):
    ov = [o for o in P['ovl'] if o['a'] <= t < o['b']]
    full = [o for o in ov if o['kind'] in ('sting', 'disclaimer', 'leak', 'skip', 'call')]
    if full:
        o = full[-1]; tt = t - o['a']
        if o['kind'] == 'sting': return sting_frame(tt) if tt < 2.5 else frame_img(R + '/production/graphics/ep01_panels/p10_show_sting.png', 'punch', 0, tt - 2.5, 5)
        if o['kind'] == 'disclaimer': return disclaimer_frame(tt)
        if o['kind'] == 'skip': return skip_card(o, tt)
        if o['kind'] == 'call': return frame_img(R + '/production/graphics/ep01_panels/p1_phone_call.png', 'punch' if tt < 0.4 else 'in', tt / 1.6, tt, 11)
        CARD = 1.0
        if tt < CARD: return graphic(LEAKCARD[o['n']], tt, shake=True)
        bgc = cached('cardbg' + str(o['n']), lambda: graphic(LEAKCARD[o['n']], 5, False))
        return phone_frame(bgc, o['img'], tt - CARD + 0.25, o['stamp'])
    dr = [o for o in ov if o['kind'] == 'drumroll']
    if dr:
        tt = t - dr[0]['a']; src = FR + '/host_verdict.png' if tt > 2 else FR + '/studio_wide_3_seated.png'
        fr = frame_img(src, 'in', min(1, tt / 4), tt, 7)
    else:
        fr = base(t)
    fr = fr.convert('RGBA')
    for o in ov:
        if o['kind'] == 'caption':
            s = shot_at(t)
            if s and s['kind'] == 'clip': continue
            fr.alpha_composite(caption_layer(o, t))
            for sp in o['specials']:
                if sp['kind'] == 'stamp' and t >= sp['t']:
                    global PLATE
                    if PLATE is None: PLATE = stamp_plate('SARKARI DAFTAR HO!')
                    k = min(1, (t - sp['t']) / 0.12); sc = 1.7 - 0.7 * k
                    p2 = PLATE.resize((int(PLATE.width * sc), int(PLATE.height * sc)), Image.BILINEAR)
                    ox, oy = ((random.randint(-10, 10), random.randint(-6, 6)) if 0.12 < t - sp['t'] < 0.35 else (0, 0))
                    fr.alpha_composite(p2, ((W - p2.width) // 2 + ox, 560 - p2.height // 2 + oy))
        elif o['kind'] == 'score':
            L = score_layer(o['sa'], o['sb'], t - o['a']); tt = t - o['a']
            k = min(1, tt / 0.25); y = int(-200 + 260 * (1 - (1 - k) ** 3))
            if o['b'] - t < 0.3: y = int(60 - 260 * (1 - (o['b'] - t) / 0.3))
            fr.alpha_composite(L, ((W - L.width) // 2, y))
    return fr.convert('RGB')

def frames(a, b):
    os.makedirs(OUTD, exist_ok=True)
    n0, n1 = int(round(a * FPS)), int(round(b * FPS))
    for n in range(n0, n1):
        p = f'{OUTD}/{n:06d}.jpg'
        if os.path.exists(p): continue
        compose(n / FPS).save(p, quality=88)

if __name__ == '__main__':
    if sys.argv[1] == 'prep': prep()
    elif sys.argv[1] == 'frames': frames(float(sys.argv[2]), float(sys.argv[3]))
    elif sys.argv[1] == 'test':
        for t in map(float, sys.argv[2:]): compose(t).save(f'{V}/test_{t}.jpg', quality=85)
