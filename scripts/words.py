"""Word timestamps with faster-whisper. usage: python words.py audio out.json [model]"""
import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small.en", device="cpu", compute_type="int8")
segs, _ = m.transcribe(sys.argv[1], language="en", word_timestamps=True, vad_filter=False)
words = [[round(float(w.start), 2), round(float(w.end), 2), w.word.strip()] for s in segs for w in s.words]
json.dump(words, open(sys.argv[2], 'w'))
for w in words: print(w)
