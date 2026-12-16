"""QC: re-transcribe the FINAL video's audio and diff against the script; frame contact sheets."""
import sys, re, difflib, subprocess, json, os, numpy as np
from faster_whisper import WhisperModel
vid = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-ac", "1", "-ar", "16000", "-f", "f32le", "/tmp/qc.raw"], check=True)
a = np.fromfile("/tmp/qc.raw", dtype=np.float32)
segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(a, beam_size=5)
hyp = " ".join(s.text for s in segs)
ones = "zero one two three four five six seven eight nine ten".split()
def norm(s):
    s = s.replace("%", " percent").replace("100", "one hundred")
    s = re.sub(r"\b(\d)\b", lambda m: ones[int(m.group())], s); s = s.replace("10", "ten").replace("20", "twenty")
    return re.findall(r"[a-z']+", s.lower())
ref = norm(" ".join(l["text"] for l in json.load(open(os.path.join(HERE, "voice.wav.json")))))
H = norm(hyp)
errs = [(op, " ".join(ref[i1:i2]), " ".join(H[j1:j2])) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ref, H, autojunk=False).get_opcodes() if op != "equal"]
print("WORDS", len(ref), "MISMATCHES", errs if errs else "none")
