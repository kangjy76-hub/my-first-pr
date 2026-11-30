import numpy as np, soundfile as sf, sys
SR = 44100; DUR = float(sys.argv[1]); BPM = 104; beat = 60 / BPM
N = int(SR * DUR); out = np.zeros(N, np.float32)
def note(f, t0, dur, amp, kind="pluck"):
    i0 = int(t0 * SR); n = int(dur * SR)
    if i0 >= N: return
    n = min(n, N - i0); t = np.arange(n) / SR
    if kind == "pluck":   # marimba/kalimba-like
        w = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*30) + 0.15*np.sin(2*np.pi*f*2*t)
        env = np.exp(-t * 6) * np.minimum(1, t * 400)
    elif kind == "pad":
        w = sum(np.sin(2*np.pi*f*h*t + h) / h**1.3 for h in (1, 2, 3)) * (1 + 0.1*np.sin(2*np.pi*0.5*t))
        env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    elif kind == "bass":
        w = np.sin(2*np.pi*f*t) + 0.2*np.sin(2*np.pi*f*2*t); env = np.exp(-t * 3) * np.minimum(1, t * 200)
    out[i0:i0+n] += (w * env * amp).astype(np.float32)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [(60, [60, 64, 67, 72]), (57, [57, 60, 64, 69]), (53, [53, 57, 60, 65]), (55, [55, 59, 62, 67])]  # C Am F G
arp = [0, 2, 1, 3, 2, 1, 3, 2]
bar = 4 * beat; t = 0.0; b = 0
rng = np.random.default_rng(1)
while t < DUR:
    root, ch = prog[b % 4]
    for m in ch[:3]: note(mid(m), t, bar, 0.035, "pad")
    note(mid(root - 24), t, beat * 1.8, 0.22, "bass"); note(mid(root - 24), t + 2 * beat, beat * 1.8, 0.18, "bass")
    for k in range(8):
        note(mid(ch[arp[k]] + 12), t + k * beat / 2, beat * 1.2, 0.09 if k % 2 == 0 else 0.06)
    for k in range(4):   # soft kick + shaker
        i0 = int((t + k * beat) * SR); n = int(0.18 * SR)
        if k in (0, 2) and i0 + n < N:
            tt = np.arange(n) / SR; out[i0:i0+n] += (np.sin(2*np.pi*(50 + 80*np.exp(-tt*30))*tt) * np.exp(-tt*18) * 0.25).astype(np.float32)
        for h in (0, 0.5):
            j0 = int((t + (k + h) * beat) * SR); m = int(0.05 * SR)
            if j0 + m < N: out[j0:j0+m] += (rng.standard_normal(m) * np.exp(-np.arange(m)/SR*90) * (0.03 if h else 0.018)).astype(np.float32)
    t += bar; b += 1
fade = int(1.5 * SR); out[-fade:] *= np.linspace(1, 0, fade); out[:int(0.3*SR)] *= np.linspace(0, 1, int(0.3*SR))
out /= np.abs(out).max() * 1.1
sf.write(sys.argv[2], np.stack([out, out], 1), SR)
