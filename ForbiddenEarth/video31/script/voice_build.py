"""Build Forbidden Earth video31 narration with Kokoro (am_michael, speed 0.95).

Usage: python voice_build.py script_original.txt out_dir [--check]
"""
import os, re, subprocess, sys

SR = 24000
VOICE, SPEED = "am_michael", 0.95
PARA_GAP, SECTION_GAP = 0.4, 0.8

# 1) Numbers, years, units, symbols -> words. Every numeric token must be listed here.
NUM = {"1200s":"twelve hundreds", "1350s":"thirteen fifties", "150":"one hundred fifty", "1692":"sixteen ninety-two", "1799":"seventeen ninety-nine", "180":"one hundred eighty", "1807":"eighteen oh seven", "1810":"eighteen ten", "1811":"eighteen eleven", "1920s":"nineteen twenties", "1923":"nineteen twenty-three", "1944":"nineteen forty-four", "1949":"nineteen forty-nine", "1990s":"nineteen nineties", "1998":"nineteen ninety-eight", "2005":"two thousand five", "2009":"two thousand nine", "2015":"twenty fifteen", "2019":"twenty nineteen", "35":"thirty-five", "386":"three eighty-six", "491":"four ninety-one", "495":"four ninety-five", "708":"seven oh eight", "777":"seven hundred seventy-seven"}
PRE = [("3,800", "three thousand eight hundred"), ("Mont-Saint-Michel", "MontSaintMichel")]
TOKEN = re.compile(r"(?<![\w.])\d[\d]*(?:\.\d+)?(?:st|nd|rd|th|s)?\b")

# 2) Pronunciation fixes (misaki/Kokoro phonemes, US).
PHON = {"Taung":"tˈWŋ","Kalat":"kəlˈɑt","Popa":"pˈOpə","Bagan":"bɑɡˈɑn","Khandi":"kˈɑndi","nats":"nˈɑts","Phuktal":"pˈuktɑl",
  "Zanskar":"zˈɑnskɑɹ","Ladakh":"lədˈɑk","Jangsem":"ʤˈɑŋsɛm","Sherap":"ʃˈɛɹɑp","Zangpo":"zˈɑŋpO","Normandy":"nˈɔɹməndi",
  "Aubert":"Obˈɛɹ","Merveille":"mɛɹvˈA","Sigiriya":"sɪɡɪɹˈijə","Kashyapa":"kˈɑʃjəpə","Sumela":"sumˈɛlə","Barnabas":"bˈɑɹnəbəs",
  "Sophronios":"sOfɹˈOniɔs","Katskhi":"kˈɑtski","Chiatura":"ʧiətˈʊɹə","Maxime":"mæksˈim","Qavtaradze":"kɑvtəɹˈɑdzə",
  "Meteora":"mɛtiˈɔɹə","Kalambaka":"kəlˈæmbəkə","Meteoron":"mɛtiˈɔɹɔn","Arbroath":"ɑɹbɹˈOθ","Paro":"pˈɑɹO","Taktsang":"tˈɑktsɑŋ",
  "Padmasambhava":"pɑdməsˈʌmbəvə","Shanxi":"ʃɑnʃˈi","Hengshan":"hˈʌŋʃɑn","Taoist":"dˈWɪst","tung":"tˈʌŋ","Pinios":"pˈiniɔs",
  "Trabzon":"tɹæbzˈɔn","Imereti":"ɪmɛɹˈɛti","qvevri":"kvˈɛvɹi","Tenzin":"tˈɛnzɪn","Rabgye":"ɹˈɑbɡjA","Hunyuan":"hunjuˈɑn",
  "Datong":"dɑtˈʊŋ","Rennie":"ɹˈɛni","Lungnak":"lˈʊŋnɑk","Padum":"pˈɑdʊm","Mandalay":"mændəlˈA","MontSaintMichel":"mˌOnsænmiʃˈɛl"}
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
        f.write("Forbidden Earth - video31 - full.mp3 (Kokoro am_michael, speed 0.95)\n")
        f.write("section          start        end          length\n")
        for n, a, b in timings:
            f.write(f"{n:<16} {fmt(a)}  {fmt(b)}  {b-a:7.3f}s\n")
        f.write(f"\nTOTAL            {fmt(t)}  ({t:.3f}s)\n")
    print(open(os.path.join(out, "timings.txt")).read())

if __name__ == "__main__":
    main()
