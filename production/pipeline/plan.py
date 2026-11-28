# Build shot list + overlay list for EP01 full video from audio timeline2.json
import json, re, subprocess, os
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'; FR = EP + '/frames'
BS = R + '/production/broll_stock'; BR = EP + '/broll'
TL = json.load(open('/workspace/work/ep01audio/timeline2.json'))
ROMAN = json.load(open('/workspace/work/ep01video/roman.json'))
DEV = {}
for f in ['voice_lines_v4.json', 'voice_lines_v4_part2.json', 'voice_lines_v4_part3.json']:
    for x in json.load(open(EP + '/' + f)): DEV[x['id']] = x
TOT = TL['total']; HOOK = TL['marks']['hook_end']

def spk(i): return DEV[i]['sp']
def tags(i): return ' '.join(re.findall(r'\[([^\]]+)\]', DEV[i]['t'])).lower()
def expr(i):
    s, tg = spk(i), tags(i)
    if s == 'R':
        if 'laugh' in tg: return 'host_laugh'
        if any(k in tg for k in ['shock', 'surpris', 'disbelief']): return 'host_shock'
        if any(k in tg for k in ['serious', 'suspense', 'decisive', 'firm', 'calm', 'sincere']): return 'host_verdict'
        return 'host_talk'
    if s == 'G':
        if 'laugh' in tg: return 'chatgpt_laugh'
        if any(k in tg for k in ['smug', 'boast', 'cool', 'roast']): return 'chatgpt_smug'
        return 'chatgpt_talk'
    if s == 'C':
        if 'laugh' in tg or 'amused' in tg: return 'claude_laugh'
        if any(k in tg for k in ['dry', 'deadpan', 'sly', 'smug']): return 'claude_skeptical'
        return 'claude_talk'
LISTEN = {'G': ['claude_skeptical', 'claude_shock'], 'C': ['chatgpt_smug', 'chatgpt_laugh'], 'R': ['chatgpt_laugh', 'claude_laugh', 'studio_wide_3_seated']}
ROUND_START = {'04', '06', '08', '09', 'N09', 'N11', '16', 'N13', 'N15', 'N16', '01', '30'}
# B-roll inserts: id -> list of (frac_a, frac_b, src, src_offset)
F02 = BR + '/02_sheru_fortunes_omni_360p.mp4'
PN = R + '/production/graphics/ep01_panels/'
INS = {
 'N01': [(0.45, 1.0, BR + '/04_sheru_throne_celebration.mp4', 0)],
 '04': [(0.0, 0.5, BR + '/01_sheru_rich_throne.mp4', 0.5)],
 '04b': [(0.35, 0.7, BS + '/01_gold_coins.mp4', 2)],
 '05b': [(0.6, 0.85, BS + '/05_calculator_coins.mp4', 1)],
 '06': [(0.3, 0.62, PN + 'p2_zero_balance.png', 0), (0.62, 1.0, BR + '/03_sheru_calculator_zero.mp4', 0)],
 '06b': [(0.3, 0.6, BS + '/06_phone_notification.mp4', 3)],
 '06c': [(0.05, 0.35, BS + '/07_phone_scrolling.mp4', 2)],
 '08': [(0.3, 0.65, PN + 'p3_mandi.png', 0), (0.65, 1.0, F02, 5.0)],
 '08b': [(0.05, 0.45, BS + '/09_vegetable_market.mp4', 1)],
 '08c': [(0.1, 0.45, BS + '/10_tomatoes_veg_stall.mp4', 0)],
 '09': [(0.25, 1.0, F02, 7.5)],
 '12': [(0.0, 0.55, PN + 'p4_naukri.png', 0)],
 '10': [(0.15, 0.5, BS + '/08_auction_gavel.mp4', 0)],
 '11': [(0.4, 0.75, BS + '/13_job_interview.mp4', 2)],
 'N09': [(0.0, 0.5, BS + '/18_mansion_aerial.mp4', 2), (0.5, 1.0, PN + 'p5_teen_step.png', 0)],
 '13': [(0.15, 0.45, BS + '/02_money_falling.mp4', 1), (0.6, 0.8, BS + '/17_luxury_car.mp4', 2)],
 '13b': [(0.15, 0.45, BS + '/09_vegetable_market.mp4', 6)],
 '15a': [(0.3, 0.6, BS + '/03_money_counting.mp4', 0)],
 '15b': [(0.15, 0.45, BS + '/04_empty_wallet.mp4', 1)],
 '16': [(0.0, 0.45, PN + 'p7_rapid_fire.png', 0), (0.45, 1.0, BS + '/20_ticking_clock.mp4', 0)],
 'N15': [(0.45, 1.0, PN + 'p8_face_off.png', 0)],
 'N18': [(0.3, 1.0, PN + 'p9_chai_finale.png', 0)],
 'N12': [(0.0, 1.0, PN + 'p6_seekh.png', 0)],
 'N17': [(0.0, 1.0, PN + 'p6_seekh.png', 0)],
 'N14': [(0.0, 1.0, PN + 'p2_zero_balance.png', 0)],
 '23': [(0.3, 0.55, BS + '/04_empty_wallet.mp4', 4), (0.7, 0.95, BS + '/05_calculator_coins.mp4', 6)],
 '24': [(0.15, 0.45, BS + '/07_phone_scrolling.mp4', 8)],
 '25b': [(0.25, 0.5, BS + '/11_chai_tea_pour.mp4', 2)],
 '26b': [(0.62, 0.8, BS + '/14_paperwork_files.mp4', 0)],
 '27': [(0.55, 0.9, BS + '/21_trophy_winner.mp4', 0)],
 '30': [(0.75, 1.0, BS + '/19_audience_applause.mp4', 0)],
 '15': [(0.0, 1.0, BS + '/15_lion_closeup.mp4', 2)],
}

INS.update({
 '17a': [(0.0, 1.0, BS + '/01_gold_coins.mp4', 5)],
 '17b': [(0.0, 1.0, BS + '/10_tomatoes_veg_stall.mp4', 1)],
 '19a': [(0.0, 0.6, PN + 'p2_zero_balance.png', 0)],
 '19b': [(0.4, 1.0, BS + '/09_vegetable_market.mp4', 9)],
 '21a': [(0.2, 0.7, BR + '/04_sheru_throne_celebration.mp4', 1)],
 '21b': [(0.4, 1.0, PN + 'p2_zero_balance.png', 0)],
 '25e': [(0.3, 0.85, BS + '/14_paperwork_files.mp4', 2)],
 '29': [(0.55, 0.85, BS + '/14_paperwork_files.mp4', 5)],
 '31': [(0.6, 0.95, PN + 'p8_face_off.png', 0)],
 '08b': [(0.05, 0.4, BS + '/09_vegetable_market.mp4', 1), (0.55, 0.85, PN + 'p3_mandi.png', 0)],
 '10': [(0.15, 0.45, BS + '/08_auction_gavel.mp4', 0), (0.6, 0.85, PN + 'p3_mandi.png', 0)],
 '13b': [(0.15, 0.4, BS + '/09_vegetable_market.mp4', 6), (0.65, 0.9, BS + '/02_money_falling.mp4', 6)],
 '15a': [(0.25, 0.5, BS + '/03_money_counting.mp4', 0), (0.7, 0.9, PN + 'p6_seekh.png', 0)],
 '15b': [(0.15, 0.4, BS + '/04_empty_wallet.mp4', 1), (0.65, 0.9, BS + '/11_chai_tea_pour.mp4', 6)],
 '06b': [(0.25, 0.5, PN + 'p2_zero_balance.png', 0), (0.62, 0.9, BS + '/06_phone_notification.mp4', 3)],
 '05b': [(0.25, 0.45, BS + '/15_lion_closeup.mp4', 5), (0.6, 0.85, BS + '/05_calculator_coins.mp4', 1)],
 '04b': [(0.2, 0.45, BR + '/01_sheru_rich_throne.mp4', 3), (0.55, 0.8, BS + '/01_gold_coins.mp4', 2)],
})
INS.update({
 '02': [(0.0, 1.0, PN + 'p11_mehmaan.png', 0)],
 'N05': [(0.0, 1.0, PN + 'p12_search_se_bada.png', 0)],
 'N06': [(0.0, 1.0, PN + 'p13_white_mouse.png', 0)],
 '06b': [(0.25, 0.5, PN + 'p13_white_mouse.png', 0), (0.62, 0.9, BS + '/06_phone_notification.mp4', 3)],
 'N08': [(0.15, 1.0, PN + 'p14_team_kis_ki.png', 0)],
 'N14': [(0.0, 1.0, PN + 'p15_calculator_bhi.png', 0)],
 'N16': [(0.3, 1.0, PN + 'p16_ek_line_mein.png', 0)],
 '32': [(0.2, 1.0, PN + 'p17_rematch.png', 0)],
 'N17': [(0.0, 1.0, PN + 'p18_mera_kya.png', 0)],
})
SHERU = {'N02': (BR + '/01_sheru_rich_throne.mp4', 1.0), 'N05': (F02, 0.0), 'N12': (F02, 2.5), 'N14': (BR + '/03_sheru_calculator_zero.mp4', 1.0), 'N17': (F02, 2.5)}
LEAK = {1: (EP + '/screenshots/chat_only/leak1_claude_q1_no_white_lion.png', 'CHAT LEAK!'),
        2: (EP + '/screenshots/chat_only/chatgpt_short_answers_full.png', 'JHOOT PAKDA GAYA'),
        3: (EP + '/screenshots/chat_only/leak3_claude_q2_long_answer.png', 'CHAT LEAK!'),
        4: (EP + '/screenshots/chat_only/leak4_chatgpt_plan_300_rupaye.png', 'CHAT LEAK!'),
        5: (EP + '/screenshots/raw/claude_challenge_after_loss.webp', 'REMATCH LOADING...')}
# special caption words: id -> list of (roman word lowercase-stripped, kind)
SPECIAL = {'25c': [('powerpoint', 'slide')], '24': [('salad', 'slide')], '08c': [('dhaniya', 'slide')], '17b': [('aalu', 'slide')],
           '26b': [('permission', 'form'), ('daftar', 'stamp')], '23': [('calculator', 'form')], '13': [('chain', 'form')]}

def words_dev(i, f):
    al = json.load(open(f.replace('.mp3', '_align.json')))
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out = []; cur = None; inb = False
    for c, a, b in zip(ch, st, en):
        if c == '[': inb = True; continue
        if c == ']': inb = False; continue
        if inb: continue
        if c.strip() == '' or c in '.,!?:;"\'…।-':
            if cur: out.append(cur); cur = None
            continue
        if cur is None: cur = [a, b]
        else: cur[1] = b
    if cur: out.append(cur)
    return out
def phrases(i, f, t0):
    rw = ROMAN[i].split(); dw = words_dev(i, f)
    nR, nD = len(rw), max(1, len(dw))
    def wt(k):
        j = min(nD - 1, int(round(k * nD / nR))); return t0 + dw[j][0]
    chunks = []; cur = []
    for k, w in enumerate(rw):
        cur.append(k)
        if len(cur) >= 5 or re.search(r'[.,!?:]$|\.\.\.$', w) and len(cur) >= 2:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for c in chunks:
        out.append(dict(a=wt(c[0]), words=[rw[k] for k in c], idx=c))
    for n in range(len(out) - 1): out[n]['b'] = out[n + 1]['a']
    out[-1]['b'] = None
    specials = []
    for (key, kind) in SPECIAL.get(i, []):
        for k, w in enumerate(rw):
            if re.sub(r'[^a-z]', '', w.lower()) == key:
                specials.append(dict(k=k, kind=kind, t=wt(k))); break
    return out, specials

shots = []   # dict(a,b,kind,src,off,mode)
ovl = []     # dict(a,b,kind,...)
lines = [e for e in TL['events'] if e['kind'] == 'line']
events = TL['events']
# base shots from lines and clips, filling gaps forward
seq = [e for e in events if e['kind'] in ('line', 'clip')]
prev_end = HOOK
lst = 0
for e in seq:
    a, b = prev_end, e['e']
    if e['kind'] == 'clip':
        shots.append(dict(a=e['t'], b=e['e'], kind='clip', src=e['src'], off=e.get('off', 0)))
        if e['t'] > prev_end: shots.append(dict(a=prev_end, b=e['t'], kind='img', src=FR + '/studio_wide_3_seated.png', mode='in'))
        prev_end = b; continue
    i = e['id']; s = spk(i); d = e['e'] - e['t']
    if s == 'S':
        src, off = SHERU[i]; shots.append(dict(a=a, b=b, kind='vid', src=src, off=max(0, off - (e['t'] - a)), fit='cover'))
        for (fa, fb, src2, off2) in INS.get(i, []):
            shots.append(dict(a=e['t'] + d * fa, b=e['t'] + d * fb, kind='img', src=src2, mode='in', top=True))
    else:
        main = FR + '/' + expr(i) + '.png'
        segs = []
        st = a
        if i in ROUND_START:
            segs.append((st, min(e['t'] + 1.4, b), FR + '/studio_wide_3_seated.png', 'out')); st = min(e['t'] + 1.4, b)
        if d > 5.5 and i not in INS:
            mid = e['t'] + d * 0.55; lst += 1
            L = LISTEN[s][lst % len(LISTEN[s])]
            segs += [(st, mid, main, 'in'), (mid, mid + 1.3, FR + '/' + L + '.png', 'punch'), (mid + 1.3, b, main, 'in')]
        else:
            segs.append((st, b, main, 'in'))
        for (x, y, im, m) in segs:
            if y > x: shots.append(dict(a=x, b=y, kind='img', src=im, mode=m))
        for (fa, fb, src, off) in INS.get(i, []):
            if src.endswith('.png'): shots.append(dict(a=e['t'] + d * fa, b=e['t'] + d * fb, kind='img', src=src, mode='in', top=True))
            else: shots.append(dict(a=e['t'] + d * fa, b=e['t'] + d * fb, kind='vid', src=src, off=off, fit='cover', top=True))
    ph, sp = phrases(i, e['f'], e['t'])
    ovl.append(dict(kind='caption', a=e['t'], b=e['e'], id=i, sp=s, phrases=ph, specials=sp))
    prev_end = b
if prev_end < TOT: shots.append(dict(a=prev_end, b=TOT, kind='img', src=FR + '/studio_wide_3_seated.png', mode='out'))
for e in events:
    k = e['kind']
    if k == 'sting': ovl.append(dict(kind='sting', a=e['t'], b=e['t'] + 3.6))
    elif k == 'disclaimer': ovl.append(dict(kind='disclaimer', a=e['t'], b=e['e']))
    elif k == 'leak': ovl.append(dict(kind='leak', a=e['t'], b=e['e'], n=e['n'], img=LEAK[e['n']][0], stamp=LEAK[e['n']][1]))
    elif k == 'skip':
        nsk = sum(1 for o in ovl if o['kind'] == 'skip'); card = [None, 'skip_kalpana', 'skip_money_advice'][min(nsk, 2)]
        ovl.append(dict(kind='skip', a=e['t'], b=e['e'], card=card))
    elif k == 'score': ovl.append(dict(kind='score', a=e['t'], b=e['e'] + 1.5, sa=e['a'], sb=e['b']))
    elif k == 'call': ovl.append(dict(kind='call', a=e['t'], b=e['e']))
    elif k == 'drumroll': ovl.append(dict(kind='drumroll', a=e['t'], b=e['e']))
json.dump(dict(total=TOT, hook=HOOK, shots=shots, ovl=ovl), open('/workspace/work/ep01video/plan.json', 'w'), indent=0)
print(len(shots), len(ovl), round(TOT, 1))
