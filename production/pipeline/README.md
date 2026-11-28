# The Bot Panel episode pipeline (reusable)
1. Voices: write voice_lines JSON (id, sp R/G/C/S, Devanagari text with emotion tags) -> generate with eleven_v4 /with-timestamps (gen script in episodes/ep01.../voices/gen*.py). Keeps _align.json per line for caption timing.
2. Audio: build_audio2.py = the episode timeline in code (say(id), clip(meme), fx(sfx), ev(leak/skip/score/...)). Writes timeline2.json + full mix (voice bus + SFX bus + ducked music, loudnorm -14).
3. Plan: plan.py maps every line to frames (speaker + expression from tags, reaction cutaways, punch zooms), B-roll inserts (INS), Sheru clips, CHAT LEAK screenshots, special caption words (SPECIAL), roman captions (roman.json).
4. Render: render_full.py prep (pre-composes video clips: full-screen 16:9 or feathered panel, logo blur boxes) then runchunk.sh A B (2 workers) -> frames/ -> ffmpeg encode + audio.
Reusable art: episodes/*/frames (seated studio frames per character x expression), brand/final, production/captions (Royal's caption rules), sfx/, music/, broll_stock/, meme_library/.
For a new episode: new frames only if new guests (Gemini, Grok, DeepSeek); copy these scripts, change INS/SPECIAL/LEAK/roman and the timeline in build_audio2.py.
