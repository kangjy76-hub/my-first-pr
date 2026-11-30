import json, numpy as np, soundfile as sf, sys
st = json.load(open("starts.json")); SR = 44100; N = int(SR * st["total"]) + SR
v = np.zeros(N, np.float32)
for i, s in enumerate(st["starts"]):
    x, sr = sf.read(f"voice_tc/n{i:02d}.wav", dtype="float32"); assert sr == SR
    i0 = int(s * SR); v[i0:i0+len(x)] += x
sf.write("voice_track.wav", v[:int(SR * st["total"])], SR)
