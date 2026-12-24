import sys, wave, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
for f in sys.argv[1:]:
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    seg, info = m.transcribe(a, language="id", vad_filter=True)
    print("==", f, info.duration)
    for s in seg: print("%.1f-%.1f %s" % (s.start, s.end, s.text))
