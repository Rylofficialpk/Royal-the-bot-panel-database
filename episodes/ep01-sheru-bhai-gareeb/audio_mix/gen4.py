import json, subprocess, base64, os, sys, time
EP = '/workspace/work/rtbp/episodes/ep01-sheru-bhai-gareeb'
OUT = '/workspace/work/ep01voices/out'; os.makedirs(OUT, exist_ok=True)
V = {'R': 'jBZwDQIWcJDdCLm51NlD', 'G': 'unEFMOkn1ERDgzALVe2Z', 'C': 'LeAiLsg4dAEgTA94l0il', 'S': 'DgJXQ00mgwDvbnq7AwKh'}
lines = json.load(open(EP + '/voice_lines_v4_part3.json'))
def credits():
    return json.loads(subprocess.check_output(['curl', '-s', 'https://api.elevenlabs.io/v1/user/subscription']))
s0 = credits(); print('start used', s0['character_count'], 'limit', s0['character_limit'], flush=True)
for L in lines:
    mp3 = f"{OUT}/{L['id']}_{L['sp']}.mp3"
    if os.path.exists(mp3): continue
    body = {'text': L['t'], 'model_id': 'eleven_v4', 'language_code': 'hi', 'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8}}
    for attempt in range(3):
        r = subprocess.run(['curl', '-s', '-X', 'POST', f"https://api.elevenlabs.io/v1/text-to-speech/{V[L['sp']]}/with-timestamps?output_format=mp3_44100_128",
                            '-H', 'Content-Type: application/json', '-d', json.dumps(body, ensure_ascii=False)], capture_output=True, text=True)
        try:
            j = json.loads(r.stdout); open(mp3, 'wb').write(base64.b64decode(j['audio_base64']))
            json.dump(j.get('alignment'), open(mp3.replace('.mp3', '_align.json'), 'w'), ensure_ascii=False)
            print('ok', L['id'], flush=True); break
        except Exception as e:
            print('ERR', L['id'], r.stdout[:300], flush=True); time.sleep(3)
    else:
        sys.exit(1)
s1 = credits(); print('used this run', s1['character_count'] - s0['character_count'], 'left', s1['character_limit'] - s1['character_count'])
