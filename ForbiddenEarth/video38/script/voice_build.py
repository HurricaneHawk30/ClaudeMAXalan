"""Build Forbidden Earth video38 narration with Kokoro (am_michael, speed 0.95).

Usage: python voice_build.py script_original.txt out_dir [--check]
"""
import os, re, subprocess, sys

SR = 24000
VOICE, SPEED = "am_michael", 0.95
PARA_GAP, SECTION_GAP = 0.4, 0.8

# 1) Numbers, years, units, symbols -> words. Every numeric token must be listed here.
NUM = {"1":"first", "2":"two", "28":"twenty-eighth", "31":"thirty-first", "1583":"fifteen eighty-three", "1870":"eighteen seventy", "1892":"eighteen ninety-two", "1896":"eighteen ninety-six", "1904":"nineteen oh four", "1923":"nineteen twenty-three", "1932":"nineteen thirty-two", "1978":"nineteen seventy-eight", "1985":"nineteen eighty-five", "1989":"nineteen eighty-nine", "1994":"nineteen ninety-four", "1996":"nineteen ninety-six", "2000":"two thousand", "2003":"two thousand three", "2005":"two thousand five", "2006":"two thousand six", "2009":"two thousand nine", "2010":"twenty ten", "2014":"twenty fourteen", "2024":"twenty twenty-four", "2025":"twenty twenty-five", "2026":"twenty twenty-six"}
PRE = [("SkyJump", "Sky Jump"), ("nine Gs", "nine gees")]
TOKEN = re.compile(r"(?<![\w.])\d[\d]*(?:\.\d+)?(?:st|nd|rd|th|s)?\b")

# 2) Pronunciation fixes (misaki/Kokoro phonemes, US).
PHON = {"Bakken":"bˈɑkən","Pjerrot":"pjɛɹˈɑt","Piil":"pˈil","Rutschebanen":"ɹˈuʧəbˌɑnən","Energylandia":"ˌɛnəɹʤilˈændiə","Zator":"zˈɑtɔɹ",
  "Kraków":"kɹˈɑkuf","Zadra":"zˈɑdɹə","Hyperion":"hIpˈɪɹiən","Nagashima":"nˌɑɡəʃˈimə","Kuwana":"kuwˈɑnə","Nagoya":"nəɡˈYə","Kingda":"kˈɪŋdə","Ka":"kˈɑ",
  "Toro":"tˈOɹO","Sandusky":"səndˈʌski","Yas":"jˈæs","Abu":"ˈɑbu","Dhabi":"dˈɑbi","Ferrari":"fəɹˈɑɹi","Rossa":"ɹˈOsə","Monza":"mˈɑnzə",
  "Qiddiya":"kɪdˈiə","Riyadh":"ɹijˈɑd","Tuwaiq":"tuwˈAk","Maxim":"mˈæksɪm","dives":"dˈIvz"}
NAME = re.compile(r"\b(" + "|".join(PHON) + r")\b")

def parse(path):
    secs, cur = [], None
    for line in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"^===\s*(\S+)\s*===$", line.strip())
        if m:
            cur = (m.group(1), []); secs.append(cur)
        elif line.strip() and cur:
            cur[1].append(line.strip())
    return secs

def normalize(p):
    for a, b in PRE: p = p.replace(a, b)
    def num(m):
        t = m.group(0)
        if t not in NUM: raise SystemExit(f"No spelling for number token {t!r} in: {p}")
        return NUM[t]
    p = TOKEN.sub(num, p)
    return NAME.sub(lambda m: f"[{m.group(1)}](/{PHON[m.group(1)]}/)", p)

def main():
    src, out = sys.argv[1], sys.argv[2]
    secs = [(n, [normalize(p) for p in ps]) for n, ps in parse(src)]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "script_tts.txt"), "w", encoding="utf-8") as f:
        for n, ps in secs: f.write(f"=== {n} ===\n" + "\n\n".join(ps) + "\n\n")
    from kokoro import KPipeline
    import numpy as np, soundfile as sf
    pipe = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    if "--check" in sys.argv:
        for n, ps in secs:
            for p in ps:
                _, toks = pipe.g2p(p)
                bad = [t.text for t in toks if not t.phonemes or "❓" in (t.phonemes or "")]
                if bad: print(n, "UNKNOWN:", bad)
        return
    def enc(audio, mp3):
        wav = mp3[:-4] + ".tmp.wav"
        sf.write(wav, audio, SR)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "44100", "-codec:a", "libmp3lame",
                        "-b:a", "192k", mp3], check=True)
        os.remove(wav)  # temp file created just above
    full, timings, t = [], [], 0.0
    for i, (n, ps) in enumerate(secs):
        parts = []
        for j, p in enumerate(ps):
            if j: parts.append(np.zeros(int(PARA_GAP * SR), dtype=np.float32))
            parts += [r.audio.numpy() for r in pipe(p, voice=VOICE, speed=SPEED, split_pattern=None)]
        sec = np.concatenate(parts).astype(np.float32)
        enc(sec, os.path.join(out, f"{n}.mp3"))
        if i:
            full.append(np.zeros(int(SECTION_GAP * SR), dtype=np.float32)); t += SECTION_GAP
        start = t; t += len(sec) / SR
        timings.append((n, start, t)); full.append(sec)
        print(f"OK {n}.mp3 {len(sec)/SR:.2f}s", flush=True)
    enc(np.concatenate(full), os.path.join(out, "full.mp3"))
    fmt = lambda s: f"{int(s//60):02d}:{s%60:06.3f}"
    with open(os.path.join(out, "timings.txt"), "w", encoding="utf-8") as f:
        f.write("Forbidden Earth - video38 - full.mp3 (Kokoro am_michael, speed 0.95)\n")
        f.write("section          start        end          length\n")
        for n, a, b in timings:
            f.write(f"{n:<16} {fmt(a)}  {fmt(b)}  {b-a:7.3f}s\n")
        f.write(f"\nTOTAL            {fmt(t)}  ({t:.3f}s)\n")
    print(open(os.path.join(out, "timings.txt")).read())

if __name__ == "__main__":
    main()
