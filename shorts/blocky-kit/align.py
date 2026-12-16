"""Verify TTS against the script and write per-word timings. usage: align.py voice.wav"""
import sys, json, re, difflib, soundfile as sf, numpy as np
from faster_whisper import WhisperModel
wav = sys.argv[1]; lines = json.load(open(wav + ".json"))
a, sr = sf.read(wav); a = a.astype(np.float32)
a16 = np.interp(np.arange(0, len(a), sr/16000), np.arange(len(a)), a).astype(np.float32)
segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(a16, beam_size=5, word_timestamps=True)
ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
tens = {"20":"twenty","30":"thirty","40":"forty","50":"fifty","60":"sixty","70":"seventy","80":"eighty","90":"ninety"}
def num2w(n):
    n = int(n)
    if n < 20: return ones[n]
    if n < 100: return tens[str(n//10*10)] + ("" if n % 10 == 0 else " " + ones[n % 10])
    if n < 1000: return ones[n//100] + " hundred" + ("" if n % 100 == 0 else " " + num2w(n % 100))
    return str(n)
def norm(s):
    s = s.replace("%", " percent"); s = re.sub(r"\d+", lambda m: num2w(m.group()), s)
    return re.findall(r"[a-z']+", s.lower())
hyp = []
for s in segs:
    for w in s.words:
        tk = norm(w.word); d = (w.end - w.start) / max(1, len(tk))
        for i, x in enumerate(tk): hyp.append((x, w.start + i*d, w.start + (i+1)*d))
script = []
for li, L in enumerate(lines):
    for w in L["text"].replace('"', "").split():
        n = norm(w); script.append([w.strip(".,?!"), n[0] if n else w.lower(), li, None, None])
sm = difflib.SequenceMatcher(None, [s[1] for s in script], [h[0] for h in hyp], autojunk=False)
errs = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for k in range(i2-i1): script[i1+k][3], script[i1+k][4] = hyp[j1+k][1], hyp[j1+k][2]
    else: errs.append((op, " ".join(s[1] for s in script[i1:i2]), " ".join(h[0] for h in hyp[j1:j2])))
for i, s in enumerate(script):
    if s[3] is None:
        prev = next((script[j][4] for j in range(i-1, -1, -1) if script[j][4] is not None), lines[s[2]]["start"])
        nxt = next((script[j][3] for j in range(i+1, len(script)) if script[j][3] is not None), prev + 0.3)
        s[3], s[4] = prev, max(prev + 0.05, nxt)
json.dump([(round(s[3],3), round(s[4],3), s[0], s[2]) for s in script], open(wav + ".words.json", "w"))
print(len(script), "words; mismatches:", errs if errs else "none")
