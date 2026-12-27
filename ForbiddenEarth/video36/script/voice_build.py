"""Build Forbidden Earth video36 narration with Kokoro (am_michael, speed 0.95).

Usage: python voice_build.py script_original.txt out_dir [--check]
"""
import os, re, subprocess, sys

SR = 24000
VOICE, SPEED = "am_michael", 0.95
PARA_GAP, SECTION_GAP = 0.4, 0.8

# 1) Numbers, years, units, symbols -> words. Every numeric token must be listed here.
NUM = {"12":"twelfth", "14":"fourteenth", "16":"sixteenth", "1849":"eighteen forty-nine", "1865":"eighteen sixty-five", "1905":"nineteen oh five", "1934":"nineteen thirty-four", "1936":"nineteen thirty-six", "1937":"nineteen thirty-seven", "1938":"nineteen thirty-eight", "1950":"nineteen fifty", "1953":"nineteen fifty-three", "1955":"nineteen fifty-five", "1967":"nineteen sixty-seven", "1990":"nineteen ninety", "2003":"two thousand three", "2008":"two thousand eight", "2012":"twenty twelve", "2014":"twenty fourteen", "2017":"twenty seventeen", "2019":"twenty nineteen", "2021":"twenty twenty-one", "2023":"twenty twenty-three", "2025":"twenty twenty-five"}
PRE = [("K2", "K two")]
TOKEN = re.compile(r"(?<![\w.])\d[\d]*(?:\.\d+)?(?:st|nd|rd|th|s)?\b")

# 2) Pronunciation fixes (misaki/Kokoro phonemes, US).
PHON = {"Goûter":"ɡutˈA","Couloir":"kulwˈɑɹ","Mont":"mˌɔn","Blanc":"blˈɑŋ","Zermatt":"zɛɹmˈɑt","Whymper":"wˈɪmpəɹ","Matterhorn":"mˈætəɹhˌɔɹn",
  "Eiger":"ˈIɡəɹ","Grindelwald":"ɡɹˈɪndəlvˌɑld","Nordwand":"nˈɔɹtvˌɑnt","Mordwand":"mˈɔɹtvˌɑnt","Denali":"dənˈɑli","Wilcox":"wˈɪlkɑks",
  "Khumbu":"kˈumbu","Icefall":"ˈIsfˌɔl","Sherpa":"ʃˈɜɹpə","Sherpas":"ʃˈɜɹpəz","Nepali":"nəpˈɔli","Kangchenjunga":"kˌɑnʧənʤˈʌŋɡə","Sikkim":"sˈɪkɪm",
  "Nanga":"nˈɑŋɡə","Parbat":"pˈɑɹbət","Rupal":"ɹupˈɑl","Karakoram":"kˌæɹəkˈɔɹəm","serac":"səɹˈæk","Annapurna's":"ˌænəpˈʊɹnəz","Annapurna":"ˌænəpˈʊɹnə",
  "Himalayas":"hˌɪməlˈAəz","Himalayan":"hˌɪməlˈAən","Fahrenheit":"fˈɛɹənhˌIt","monsoon":"mɑnsˈun"}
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
        f.write("Forbidden Earth - video36 - full.mp3 (Kokoro am_michael, speed 0.95)\n")
        f.write("section          start        end          length\n")
        for n, a, b in timings:
            f.write(f"{n:<16} {fmt(a)}  {fmt(b)}  {b-a:7.3f}s\n")
        f.write(f"\nTOTAL            {fmt(t)}  ({t:.3f}s)\n")
    print(open(os.path.join(out, "timings.txt")).read())

if __name__ == "__main__":
    main()
