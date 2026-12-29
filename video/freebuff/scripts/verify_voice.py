import sys, json
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lines import LINES
model = WhisperModel("base.en", device="cpu", compute_type="int8")
voice = sys.argv[1]
d = ROOT / "audio" / "kokoro" / voice
for key, text in LINES:
    x, sr = sf.read(d / f"{key}.wav", dtype="float32")
    y = resample_poly(x, 16000, sr).astype(np.float32)
    segs, info = model.transcribe(y, word_timestamps=True, beam_size=3)
    words = [w for s in segs for w in s.words]
    got = ' '.join(w.word.strip() for w in words)
    print(key, '|', got, '| last', round(words[-1].end,2) if words else None)
