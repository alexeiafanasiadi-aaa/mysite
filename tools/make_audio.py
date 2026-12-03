"""Synthesises the demo audio tracks (WAV) — encoded to MP3 afterwards with ffmpeg.

Tracks:
  rain-soundscape   layered filtered noise (rain), low drone, synthetic bird chirps, fades
  pulse-102         100 BPM beat: kick, hi-hats, bassline, pad chords, sidechain ducking, limiter
  ui-sound-kit      interface sound design: click, toggle, notification, whoosh, error, success
"""
from pathlib import Path
import wave
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
rng = np.random.default_rng(7)


def write(name, stereo):
    stereo = np.clip(stereo, -1, 1)
    data = (stereo * 32767).astype(np.int16)
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(name, f"{len(stereo)/SR:.1f}s")


def onepole_lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y


def lp_fft(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def hp_fft(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (f / cutoff) ** 4 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def fade(x, fin=2.0, fout=3.0):
    n = len(x); a = np.ones(n)
    i, o = int(fin * SR), int(fout * SR)
    a[:i] = np.linspace(0, 1, i) ** 2
    a[-o:] = np.linspace(1, 0, o) ** 2
    return x * (a[:, None] if x.ndim == 2 else a)


def norm(x, peak=0.89):
    return x / np.max(np.abs(x)) * peak


def rain():
    dur = 40; n = dur * SR; t = np.arange(n) / SR
    L = hp_fft(lp_fft(rng.normal(0, 1, n), 6000), 400)
    R = hp_fft(lp_fft(rng.normal(0, 1, n), 6000), 400)
    # droplets
    drops = np.zeros(n)
    for p in rng.integers(0, n - 2000, 900):
        k = np.arange(1500); drops[p:p + 1500] += rng.uniform(0.2, 1) * np.exp(-k / 120) * np.sin(2 * np.pi * rng.uniform(1500, 4000) * k / SR)
    swell = 0.7 + 0.3 * np.sin(2 * np.pi * t / 17)
    drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t + np.sin(t * 0.3))) * 0.18
    birds = np.zeros(n)
    for start in [6, 13.5, 21, 29, 33.5]:
        for j in range(4):
            s = int((start + j * 0.18) * SR); k = np.arange(int(0.12 * SR)); tt = k / SR
            f = 3200 + 1400 * np.sin(2 * np.pi * 9 * tt)
            birds[s:s + len(k)] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) * 0.25
    left = 0.35 * L * swell + 0.3 * drops + drone + birds * 0.9
    right = 0.35 * R * swell + 0.3 * np.roll(drops, 900) + drone + birds * 0.5
    return fade(norm(np.stack([left, right], 1)), 3, 5)


def pulse():
    bpm = 100; beat = 60 / bpm; bars = 16; n = int(bars * 4 * beat * SR); t = np.arange(n) / SR
    mix = np.zeros((n, 2)); duck = np.ones(n)
    def at(b): return int(b * beat * SR)
    k = np.arange(int(0.45 * SR)); kt = k / SR
    kick = np.sin(2 * np.pi * (45 * kt + 90 * (1 - np.exp(-kt * 30)) / 30)) * np.exp(-kt * 7)
    hat = hp_fft(rng.normal(0, 1, 4000), 7000) * np.exp(-np.arange(4000) / 500)
    for b in range(bars * 4):
        if b >= 4:
            s = at(b); e = min(n, s + len(kick)); mix[s:e] += kick[:e - s, None] * 0.9
            d = np.minimum(1, 0.35 + kt[: e - s] * 3); duck[s:e] = np.minimum(duck[s:e], d)
        for off in (0.5,) if b < 8 else (0.25, 0.5, 0.75):
            s = at(b + off); e = min(n, s + len(hat)); pan = 0.6 if off != 0.5 else 0.4
            mix[s:e, 0] += hat[: e - s] * 0.18 * pan; mix[s:e, 1] += hat[: e - s] * 0.18 * (1 - pan)
    chords = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
    def hz(m): return 440 * 2 ** ((m - 69) / 12)
    pad = np.zeros(n); bass = np.zeros(n)
    for bar in range(bars):
        ch = chords[bar % 4]; s, e = at(bar * 4), at(bar * 4 + 4); tt = t[s:e] - t[s]
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.3 + 0.0001)
        for m in ch:
            for det in (-0.08, 0.08):
                pad[s:e] += np.sign(np.sin(2 * np.pi * hz(m + det) * tt)) * 0.05 * env
        if bar >= 2:
            for step in range(8):
                ss = at(bar * 4 + step * 0.5); ee = ss + int(0.4 * beat * SR); tb = t[ss:ee] - t[ss]
                bass[ss:ee] += np.sin(2 * np.pi * hz(ch[0] - 24) * tb) * np.exp(-tb * 4) * 0.5
    pad = lp_fft(pad, 1800)
    mix[:, 0] += (pad * 0.9 + bass) * duck; mix[:, 1] += (pad * 1.1 + bass) * duck
    mix = np.tanh(mix * 1.6) / np.tanh(1.6)  # soft-clip limiter
    return fade(norm(mix), 0.5, 4)


def ui_kit():
    n = int(14 * SR); out = np.zeros(n)
    def place(sec, sig):
        s = int(sec * SR); out[s:s + len(sig)] += sig
    def tone(f, d, decay=20, wave="sin"):
        tt = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, tt.shape) if np.ndim(f) == 0 else f) / SR
        w = np.sin(ph) if wave == "sin" else np.sign(np.sin(ph)) * 0.4
        return w * np.exp(-tt * decay) * np.minimum(1, tt * 2000)
    # click
    place(0.5, tone(2200, 0.05, 90) * 0.8); place(1.0, tone(1800, 0.05, 90) * 0.8)
    # toggle on/off
    place(2.2, tone(880, 0.08, 40)); place(2.3, tone(1320, 0.12, 30))
    place(3.2, tone(1320, 0.08, 40)); place(3.3, tone(880, 0.12, 30))
    # notification chime
    for i, f in enumerate([1046.5, 1318.5, 1568]):
        place(4.5 + i * 0.11, tone(f, 0.9, 5) * 0.6)
    # whoosh
    d = 1.2; nn = int(d * SR); tt = np.arange(nn) / SR
    wh = rng.normal(0, 1, nn) * np.sin(np.pi * tt / d) ** 2
    place(6.6, lp_fft(wh, 2500) * 0.6)
    # error buzz
    place(8.6, tone(180, 0.18, 6, "sq")); place(8.85, tone(150, 0.25, 6, "sq"))
    # success arpeggio
    for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        place(10.4 + i * 0.09, tone(f, 0.7, 6) * 0.55)
    out = norm(out, 0.85)
    st = np.stack([out, np.roll(out, 220) * 0.92], 1)
    return st


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    write("rain-soundscape", rain())
    write("pulse-102", pulse())
    write("ui-sound-kit", ui_kit())
