"""Soft ambient pad synthesised with numpy (no external samples, hence royalty-free).
Slow chords Cmaj7, Am7, Fmaj7, G6 and a few bell notes."""
import sys
import wave
import numpy as np

SR, ACCORD = 44100, 8.0
DUREE = float(sys.argv[1]) if len(sys.argv) > 1 else 240   # duration in seconds, that of the video
ACCORDS = [[48, 55, 64, 71], [45, 52, 60, 67], [41, 53, 57, 64], [43, 50, 59, 64]]  # MIDI notes
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
t = np.arange(int(SR * DUREE)) / SR
g, d = np.zeros_like(t), np.zeros_like(t)

for k in range(int(DUREE / ACCORD) + 1):            # pad: overlapping bell-shaped envelopes
    t0 = k * ACCORD - 2
    env = np.clip(np.sin(np.pi * (t - t0) / (ACCORD + 4)), 0, None) ** 2 * ((t > t0) & (t < t0 + ACCORD + 4))
    for n in ACCORDS[k % 4]:
        f = hz(n)
        g += env * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) / 4
        d += env * (np.sin(2 * np.pi * f * 1.003 * t) + 0.3 * np.sin(2 * np.pi * 2.006 * f * t)) / 4

rng = np.random.default_rng(3)
for k in range(int(DUREE / 2)):                      # sparse, soft bell notes
    if rng.random() < 0.45:
        t0 = 2 * k + rng.random()
        n = ACCORDS[int(t0 // ACCORD) % 4][rng.integers(4)] + 24
        m = t >= t0
        note = np.sin(2 * np.pi * hz(n) * (t[m] - t0)) * np.exp(-(t[m] - t0) / 1.2) * 0.12
        pan = rng.random()
        g[m] += note * (1 - pan); d[m] += note * pan

fondu = np.clip(np.minimum(t / 6, (DUREE - t) / 8), 0, 1)
x = np.stack([g, d], 1) * fondu[:, None]
x = (x / np.abs(x).max() * 0.5 * 32767).astype(np.int16)
with wave.open("music_pad.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.tobytes())
