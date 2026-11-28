import subprocess, os, json
R = '/workspace/work/rtbp'; EP = R + '/episodes/ep01-sheru-bhai-gareeb'
V = EP + '/voices'; MC = EP + '/meme_clips/16x9'; MX = R + '/production/sfx/mixkit'; EL = R + '/production/sfx/elevenlabs'; MU = R + '/production/music'
W = '/workspace/work/ep01audio'; T = W + '/tmp2'; os.makedirs(T, exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
import glob
def vf(i):
    g = [f for f in glob.glob(f'{V}/{i}_*.mp3')]; assert g, i; return g[0]
SRC = {}
OFF = {}
def trimmed(src, name, a=None, b=None):
    out = f'{T}/{name}.wav'; SRC[out] = src
    af = []
    if a is not None: af.append(f'atrim={a}:{b},asetpts=PTS-STARTPTS')
    af.append('silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vn', '-af', ','.join(af), '-ar', '48000', '-ac', '2', out], check=True)
    o = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-vn', '-af', 'silencedetect=n=-40dB:d=0.02', '-f', 'null', '-'], capture_output=True, text=True).stderr
    import re
    m = re.search(r'silence_start: (-?[0-9.]+)\s.*?silence_end: ([0-9.]+)', o, re.S)
    off = float(m.group(2)) if (m and float(m.group(1)) <= 0.01) else 0.0
    OFF[out] = (a or 0) + off
    return out

voice = []   # (t, file, vol)  -> main bus (voices, memes, clip audio)
sfx = []     # (t, file, vol)
cur = 0.0
GAP = 0.35
def say(i, gap=GAP, vol=1.0):
    global cur
    cur += gap; f = vf(i); voice.append((cur, f, vol)); s = cur; cur += dur(f); EV.append(dict(kind='line', id=i, t=s, e=cur, f=f)); return s
def clip(f, gap=0.25, vol=0.9):
    global cur
    cur += gap; voice.append((cur, f, vol)); s = cur; cur += dur(f); EV.append(dict(kind='clip', src=SRC.get(f, f), off=OFF.get(f, 0), t=s, e=cur)); return s
def fx(name, at, vol=0.6, lib=None):
    p = (lib or MX) + '/' + name
    if not os.path.exists(p): p = EL + '/' + name
    sfx.append((at, p, vol))
def pause(s):
    global cur; cur += s

marks = {}
EV = []
def ev(kind, **k):
    EV.append(dict(kind=kind, t=cur, **k))
LIB = R + '/production/meme_library/16x9'
# HOOK (approved v9 audio, already mixed)
hook = T + '/hook.wav'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', EP + '/edit/v9/EP01_hook_v9.mp4', '-vn', '-ar', '48000', '-ac', '2', hook], check=True)
voice.append((0.0, hook, 1.0)); cur = dur(hook)
marks['hook_end'] = cur
# STING + DISCLAIMER
ev('sting'); fx('show_sting.mp3', cur + 0.05, 0.9, EL); fx('gavel_hit.mp3', cur + 2.6, 0.8, EL); pause(3.6)
marks['disclaimer'] = cur; ev('disclaimer', e=cur + 2.2); pause(2.2)
# INTRO
marks['intro'] = cur
say('01', 0.2); say('02', 0.25); fx('whoosh_fast_transition.mp3', cur - 0.3, 0.4); say('03', 0.3); fx('crowd_clapping_end.mp3', cur, 0.35)
say('N01', 0.5); fx('impact_whoosh_deep.mp3', cur - 0.2, 0.6)
song = trimmed(MC + '/20_sheru_song_studio.mp4', 'song'); clip(song, 0.2, 0.95); marks['song'] = cur
ev('call', e=cur + 1.6); fx('phone_ring.mp3', cur + 0.2, 0.7, EL); pause(1.6)
say('N02', 0.1); fx('lion_roar.mp3', cur - 0.4, 0.3)
say('N03', 0.35); fx('crowd_laugh.mp3', cur - 0.6, 0.4)
clip(trimmed(MC + '/02_kya_haal_hai.mp4', 'm02'), 0.3)
s = say('N04', 0.35); fx('skip_button.mp3', cur - 0.35, 0.8, EL); EV.append(dict(kind='skip', t=cur - 0.4, e=cur + 0.4))
# ROUND 1
marks['r1'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.6)
say('04'); say('04b', 0.45); fx('crowd_laugh.mp3', cur - 0.3, 0.4)
say('05', 0.3); say('05b', 0.45)
clip(trimmed(MC + '/03_ye_kya_bola_tune.mp4', 'm03'), 0.3)
ev('leak', n=1, e=cur + 2.0); fx('siren_alert.mp3', cur + 0.2, 0.7, EL); fx('camera_shutter.mp3', cur + 1.0, 0.8); pause(2.0)  # CHAT LEAK #1
say('05c', 0.2); fx('crowd_laugh_big.mp3', cur - 0.5, 0.4)
fx('phone_ring.mp3', cur + 0.1, 0.6, EL); pause(1.0); say('N05', 0.1); fx('crowd_laugh.mp3', cur - 0.2, 0.35)
ev('score', a='1', b='0', e=cur + 1.2); fx('ding_correct.mp3', cur + 0.2, 0.5); pause(1.2)  # score
# ROUND 2
marks['r2'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.5)
say('06'); say('06b', 0.45); fx('crowd_laugh.mp3', cur - 0.4, 0.4)
clip(trimmed(LIB + '/MW_meow_cat_laughing.mp4', 'mw', 0, 3.2), 0.2, 0.7)
say('N06', 0.3)
ev('skip', e=cur + 1.2); fx('skip_button.mp3', cur + 0.3, 0.8, EL); pause(1.2)  # Claude disclaimer screenshot -> SKIP
say('06c', 0.2)
clip(trimmed(MC + '/05_baat_to_sahi_hai.mp4', 'm05'), 0.3)
say('07', 0.3); ev('score', a='2', b='1', e=cur + 1.0); fx('ding_correct.mp3', cur + 0.1, 0.5); pause(1.0)
# ROUND 3
marks['r3'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.5)
say('08'); fx('coins_clinking.mp3', cur - 1.0, 0.35)
say('08b', 0.45); fx('crowd_laugh_big.mp3', cur - 0.4, 0.4)
clip(trimmed(MC + '/11_dar_sau_rupiya_dega.mp4', 'm11'), 0.3)
say('N07', 0.3); say('08c', 0.4)
clip(trimmed(LIB + '/MW_meow_cat_laughing.mp4', 'mw2', 3.2, 6.0), 0.3, 0.7)
say('08d', 0.3); fx('crowd_laugh_applause.mp3', cur - 0.3, 0.4); ev('score', a='2', b='2', e=cur + 1.0); fx('ding_correct.mp3', cur + 0.1, 0.5); pause(1.0)
# BREAK
marks['break'] = cur; fx('pop_click.mp3', cur, 0.5); say('N08', 0.4); pause(0.8)
# ROUND 4
marks['r4'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.5)
say('09'); say('10', 0.45); fx('crowd_laugh.mp3', cur - 0.3, 0.35); say('11', 0.45)
clip(trimmed(MC + '/18_shocked_guy.mp4', 'm18', 0, 2.5), 0.2)
fx('vinyl_stop_scratch.mp3', cur + 0.1, 0.6); pause(0.9)
say('12', 0.1); clip(trimmed(MC + '/09_lekin_ek_second.mp4', 'm09'), 0.3); ev('score', a='2.5', b='2.5', e=cur + 1.0); fx('ding_correct.mp3', cur + 0.1, 0.5); pause(1.0)
# ROUND 5
marks['r5'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.5)
say('N09'); fx('impact_big_cinematic.mp3', cur - 0.5, 0.4)
say('13', 0.45); clip(trimmed(MC + '/17_paisa_hi_paisa_hoga.mp4', 'm17'), 0.3)
say('N10', 0.3); ev('skip', e=cur + 1.2); fx('skip_button.mp3', cur + 0.3, 0.8, EL); pause(1.2)
say('13b', 0.2); clip(trimmed(MC + '/13_tumse_na_ho_payega.mp4', 'm13', 1.0, 4.4), 0.3)
say('14', 0.3); fx('crowd_laugh.mp3', cur - 0.5, 0.4); ev('score', a='3.5', b='2.5', e=cur + 1.0); fx('ding_correct.mp3', cur + 0.1, 0.5); pause(1.0)
# ROUND 6 (serious)
marks['r6'] = cur; fx('whoosh_fast_transition.mp3', cur, 0.3); pause(0.6)
say('N11'); say('15a', 0.6); say('15b', 0.6); say('15', 0.5); ev('score', a='4', b='3', e=cur + 1.2)
fx('phone_ring.mp3', cur + 0.2, 0.5, EL); pause(1.2); say('N12', 0.1); fx('sad_violin.mp3', cur - 1.5, 0.5, EL); fx('crowd_laugh.mp3', cur + 0.1, 0.35); pause(1.0)
marks['r6_end'] = cur
# RAPID FIRE
marks['rapid'] = cur; fx('impact_whoosh_deep.mp3', cur, 0.5); pause(0.4)
rf0 = cur
for i in ['16', '17a', '17b', '18', '19a', '19b', '20', '21a', '21b']:
    say(i, 0.3)
    if i == '17b': clip(trimmed(LIB + '/NC_00m04s_judges_laughing.mp4', 'nc', 0, 2.6), 0.2, 0.7)
fx('clock_ticking.mp3', rf0, 0.25, EL); fx('clock_ticking.mp3', rf0 + 8, 0.25, EL); fx('clock_ticking.mp3', rf0 + 16, 0.25, EL); fx('clock_ticking.mp3', rf0 + 24, 0.25, EL)
fx('buzzer_wrong.mp3', cur + 0.1, 0.4); pause(0.8)
say('22', 0.2); fx('crowd_laugh_applause.mp3', cur - 0.3, 0.35); ev('score', a='4', b='4', e=cur + 1.0); fx('ding_correct.mp3', cur + 0.1, 0.5); pause(1.0)
marks['rapid_end'] = cur
# ROAST
marks['roast'] = cur; fx('whoosh_cinematic_fast.mp3', cur, 0.5); pause(0.5)
say('N13'); say('23', 0.45); fx('crowd_laugh_big.mp3', cur - 0.3, 0.45)
clip(trimmed(MC + '/07_kya_baat_hai_sir.mp4', 'm07'), 0.3)
say('24', 0.5); clip(trimmed(MC + '/08_gajab_beizzati.mp4', 'm08'), 0.3)
say('25', 0.3); ev('score', a='5', b='4', e=cur + 1.2); fx('ding_correct.mp3', cur + 0.1, 0.5)
fx('phone_ring.mp3', cur + 0.4, 0.5, EL); pause(1.4); say('N14', 0.1); fx('phone_hangup.mp3', cur + 0.1, 0.6, EL); pause(2.0)
# FACE-OFF
marks['faceoff'] = cur; fx('impact_big_cinematic.mp3', cur, 0.45); pause(0.6)
say('N15'); say('25b', 0.45); fx('crowd_laugh.mp3', cur - 0.3, 0.4)
say('25c', 0.45); fx('gasp_cartoon_surprise.mp3', cur + 0.05, 0.5)
clip(trimmed(MC + '/14_ab_tu_sach_bol_de.mp4', 'm14'), 0.3)
ev('leak', n=2, e=cur + 2.3); fx('siren_alert.mp3', cur + 0.2, 0.7, EL); fx('camera_shutter.mp3', cur + 1.0, 0.8); pause(2.3)  # LEAK #2
say('25d', 0.2); fx('crowd_laugh.mp3', cur - 0.3, 0.4)
say('25e', 0.45); ev('leak', n=3, e=cur + 2.2); fx('siren_alert.mp3', cur + 0.4, 0.6, EL); fx('camera_shutter.mp3', cur + 1.2, 0.8); pause(2.2)  # LEAK #3
say('26', 0.2); fx('skip_button.mp3', cur - 0.6, 0.6, EL); clip(trimmed(MC + '/06_bahut_tez_ho_rahe_ho.mp4', 'm06'), 0.3)
say('26b', 0.3); fx('impact_whoosh_deep.mp3', cur - 0.7, 0.6); fx('thud.wav', cur - 0.68, 0.9, R + '/production/sfx'); fx('crowd_laugh_big.mp3', cur, 0.45); pause(1.4)
# CLOSING
marks['closing'] = cur; fx('whoosh_fast_transition.mp3', cur, 0.4); pause(0.5)
say('N16'); say('27', 0.45)
ev('leak', n=4, e=cur + 1.8); fx('siren_alert.mp3', cur + 0.3, 0.6, EL); fx('camera_shutter.mp3', cur + 1.0, 0.8); pause(1.8)  # LEAK #4
say('28', 0.2); clip(trimmed(MC + '/12_arrey_jhoot_bol_raha_hai.mp4', 'm12'), 0.3)
say('29', 0.45)
# FAISLA
marks['faisla'] = cur; ev('drumroll', e=cur + 4.0); fx('suspense_drumroll.mp3', cur + 0.2, 0.6, EL); pause(4.0)
say('30', 0.1); fx('gavel_hit.mp3', cur - 2.6, 0.8, EL); fx('crowd_laugh_applause.mp3', cur, 0.5); pause(1.2)
say('31', 0.4); ev('leak', n=5, e=cur + 1.6); fx('siren_alert.mp3', cur + 0.2, 0.5, EL); fx('camera_shutter.mp3', cur + 0.8, 0.8); pause(1.6)  # LEAK #5
say('32', 0.2)
fx('phone_ring.mp3', cur + 0.3, 0.5, EL); pause(1.3); say('N17', 0.1); fx('trombone_disappoint.mp3', cur + 0.05, 0.4)
clip(trimmed(LIB + '/CT_chin_tapak_dam_dam.mp4', 'ct', 0, 3.0), 0.2, 0.8)
say('N18', 0.6); fx('cash_register.mp3', cur + 0.05, 0.6, EL)
chai = trimmed(EP + '/broll/05_sheru_chai_100_rupees.mp4', 'chai'); clip(chai, 0.2, 0.6)
sting = T + '/song_sting.wav'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', song, '-af', 'atrim=0:3.2,afade=t=out:st=2.8:d=0.4', sting], check=True)
SRC[sting] = MC + '/20_sheru_song_studio.mp4'; OFF[sting] = OFF[song]; clip(sting, 0.1, 0.9)
clip(trimmed(MC + '/16_shabash_beta.mp4', 'm16', 0, 1.85), 0.2)
say('33', 0.4); fx('crowd_clapping_end.mp3', cur - 1.0, 0.45)
clip(trimmed(MC + '/10_end_laugh_risitas.mp4', 'm10'), 0.3, 0.8)
pause(1.0)
TOT = cur; marks['end'] = TOT
json.dump({'marks': marks, 'events': EV, 'voice': voice, 'sfx': sfx, 'total': cur}, open(W + '/timeline2.json', 'w'), indent=1)
print('TOTAL', round(TOT, 1), 'min', round(TOT / 60, 2))

def bus(events, out):
    # mix in chunks of 40 to keep ffmpeg happy
    parts = []
    for c in range(0, len(events), 40):
        ch = events[c:c + 40]; inp = ['-f', 'lavfi', '-t', f'{TOT:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']; fc = ''; lab = []
        for k, (t, f, v) in enumerate(ch):
            inp += ['-i', f]; ms = int(max(0, t) * 1000)
            fc += f'[{k + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}];'; lab.append(f'[s{k}]')
        fc += f'[0:a]{"".join(lab)}amix=inputs={1 + len(lab)}:duration=first:normalize=0[o]'
        p = f'{out}_{c}.wav'; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex', fc, '-map', '[o]', p], check=True); parts.append(p)
    inp = []; [inp.extend(['-i', p]) for p in parts]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex', f'amix=inputs={len(parts)}:duration=first:normalize=0', out], check=True)
bus(voice, T + '/voicebus.wav'); bus(sfx, T + '/sfxbus.wav')
# music bed by section (starts after hook; hook already has its own mix)
m = marks
segs = [(m['hook_end'], m['r4'], MU + '/Monkeys_Spinning_Monkeys.mp3', 0.10), (m['r4'], m['r6'], MU + '/Sneaky_Snitch.mp3', 0.10),
        (m['r6'] + 0.5, m['r6_end'], MU + '/Fluffing_a_Duck.mp3', 0.0), (m['rapid'], m['rapid_end'], MU + '/Fluffing_a_Duck.mp3', 0.09),
        (m['rapid_end'], m['faisla'], MU + '/Sneaky_Snitch.mp3', 0.10), (m['faisla'] + 4.5, TOT, MU + '/Fluffing_a_Duck.mp3', 0.10)]
inp = ['-f', 'lavfi', '-t', f'{TOT:.3f}', '-i', 'anullsrc=r=48000:cl=stereo']; fc = ''; lab = []
for k, (a, b, f, v) in enumerate([s for s in segs if s[3] > 0]):
    d = b - a; ms = int(a * 1000)
    inp += ['-stream_loop', '-1', '-i', f]
    fc += f'[{k + 1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{d:.3f},afade=t=in:d=0.8,afade=t=out:st={max(0, d - 1.0):.3f}:d=1.0,volume={v},adelay={ms}|{ms}[m{k}];'; lab.append(f'[m{k}]')
fc += f'[0:a]{"".join(lab)}amix=inputs={1 + len(lab)}:duration=first:normalize=0[o]'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + inp + ['-filter_complex', fc, '-map', '[o]', T + '/musicbus.wav'], check=True)
# duck music under voice, then final mix
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', T + '/voicebus.wav', '-i', T + '/sfxbus.wav', '-i', T + '/musicbus.wav', '-filter_complex',
    '[0:a]asplit=2[v][sc];[2:a][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[v][1:a][md]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5[o]',
    '-map', '[o]', '-ar', '48000', W + '/EP01_full_audio2.wav'], check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', W + '/EP01_full_audio2.wav', '-b:a', '192k', W + '/EP01_full_audio2.mp3'], check=True)
print('DONE', dur(W + '/EP01_full_audio2.mp3'))
