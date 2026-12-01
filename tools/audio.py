"""Synthesize background music + transition SFX (no external services), mix with VO.
usage: audio.py seg.json pops.json vo.mp3 out.wav"""
import sys, json, subprocess, numpy as np
SR = 44100
seg = json.load(open(sys.argv[1])); pops = json.load(open(sys.argv[2]))
vo_path, out = sys.argv[3], sys.argv[4]
dur = seg["dur"]; N = int(dur * SR)
rng = np.random.default_rng(7)

def pluck(freq, length, damp=0.996):
    n = int(SR / freq); buf = rng.uniform(-1, 1, n); out = np.zeros(int(length * SR))
    for i in range(len(out)):
        out[i] = buf[i % n]; buf[i % n] = damp * 0.5 * (buf[i % n] + buf[(i + 1) % n])
    return out

def note(m): return 440 * 2 ** ((m - 69) / 12)

# --- music: bright pluck progression C G Am F, 104 bpm ---
bpm = 104; beat = 60 / bpm
prog = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
music = np.zeros(N + SR)
cache = {}
def P(m, l):
    k = (m, l)
    if k not in cache: cache[k] = pluck(note(m), l)
    return cache[k]
t = 0.0; bar = 0
while t < dur:
    ch = prog[bar % 4]
    pattern = [0, 1, 2, 1, 0, 2, 1, 2]  # arpeggio eighths
    for j, idx in enumerate(pattern):
        st = int((t + j * beat / 2) * SR); s = P(ch[idx] + 12, 0.6) * 0.32
        music[st:st + len(s)] += s[:len(music) - st]
    b = P(ch[0] - 12, 1.2) * 0.45  # bass on 1 and 3
    for k in (0, 2):
        st = int((t + k * beat) * SR); music[st:st + len(b)] += b[:len(music) - st]
    # soft kick + shaker
    for k in range(4):
        st = int((t + k * beat) * SR); L = int(0.18 * SR); tt = np.arange(L) / SR
        kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 18) * 0.5
        music[st:st + L] += kick[:len(music) - st]
        for h in (0.5,):
            st2 = int((t + (k + h) * beat) * SR); L2 = int(0.05 * SR)
            sh = rng.normal(0, 1, L2) * np.exp(-np.arange(L2) / SR * 80) * 0.08
            sh = np.diff(sh, prepend=0)
            music[st2:st2 + L2] += sh[:len(music) - st2]
    t += 4 * beat; bar += 1
music = music[:N]
music /= np.max(np.abs(music)) + 1e-9
fade = int(1.2 * SR); music[-fade:] *= np.linspace(1, 0, fade); music[:int(.3*SR)] *= np.linspace(0, 1, int(.3*SR))

# --- sfx ---
sfx = np.zeros(N + SR)
def whoosh(at):
    # soft airy swoosh: low-passed noise, gentle swell, no harsh highs
    L = int(0.38 * SR); tt = np.arange(L) / SR
    n = rng.normal(0, 1, L)
    for w in (12, 12, 8):
        n = np.convolve(n, np.ones(w) / w, 'same')
    env = np.sin(np.pi * tt / tt[-1]) ** 3
    s = n / (np.max(np.abs(n)) + 1e-9) * env * 0.12
    st = max(int(at * SR) - int(0.19 * SR), 0)
    sfx[st:st + L] += s[:len(sfx) - st]
def pop(at):
    L = int(0.12 * SR); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * (500 + 900 * tt / tt[-1]) * tt) * np.exp(-tt * 35) * 0.45
    st = int(at * SR); sfx[st:st + L] += s[:len(sfx) - st]
for i, (st, _) in enumerate(seg["seg"]):
    if i > 0: whoosh(st)
for p in pops: pop(p)
sfx = sfx[:N]

# --- voice + ducking ---
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", vo_path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True).stdout
vo = np.frombuffer(raw, np.int16).astype(float) / 32768; v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]
envv = np.convolve(np.abs(v), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
duck = 1 - 0.55 * np.clip(envv / (envv.max() * 0.35 + 1e-9), 0, 1)
mixed = v * 1.0 + music * 0.16 * duck + sfx * 0.55
mixed /= max(1.0, np.max(np.abs(mixed)) / 0.97)
st = np.stack([mixed, mixed], 1)
import wave
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", dur)
