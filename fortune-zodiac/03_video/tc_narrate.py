import sys, os, json, re, numpy as np, soundfile as sf
sys.path.insert(0, sys.argv[1]); import tc
OUT, VOICE = sys.argv[2], sys.argv[3]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "narrate.py")).read()
LINES = eval(re.search(r"LINES = (\[.*?\])\n", src, re.S).group(1))
os.makedirs(OUT, exist_ok=True); lens = []
for i, t in enumerate(LINES):
    p = f"{OUT}/raw{i:02d}.wav"
    if not os.path.exists(p): assert tc.tts(t, VOICE, p, emotion="happy", intensity=1.0, tempo=1.08), t
    x, sr = sf.read(p, dtype="float32")
    if x.ndim > 1: x = x.mean(1)
    a = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, a[0] - 600): a[-1] + 1800]
    sf.write(f"{OUT}/n{i:02d}.wav", x, sr); lens.append(len(x) / sr); print(i, round(lens[-1], 2), t)
json.dump({"sr": sr, "lens": lens}, open(f"{OUT}/lens.json", "w")); print("speech total", round(sum(lens), 1))
