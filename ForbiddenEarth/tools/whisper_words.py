"""Word timestamps + sentence list for a narration (faster-whisper small.en, CPU).
python whisper_words.py full.mp3 out_dir   -> out_dir/words_full.json ([start, end, word]) + sentences.txt + transcript.txt"""
import json, os, sys
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
import subprocess, numpy as np
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.float32)
segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5, vad_filter=False)
words, sents = [], []
for s in segs:
    for w in s.words: words.append([round(w.start, 2), round(w.end, 2), w.word.strip()])
    sents.append((s.start, s.end, s.text.strip()))
json.dump(words, open(os.path.join(out, "words_full.json"), "w"))
with open(os.path.join(out, "sentences.txt"), "w") as f:
    for a, b, t in sents: f.write(f"{a:7.2f} {b:7.2f} {t}\n")
print("words", len(words))
