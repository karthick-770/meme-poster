"""Sound for a reel, made only with numpy: a soft plucked tune (Mohanam scale), light drum, and kitchen sounds. python3 auto/reel_sound.py DIR out.wav
DIR/post.json slides may have reel.sound: whistle, sizzle, boil, pour."""
import json, sys, wave, numpy as np
import os
if os.path.exists(sys.argv[1] + '/film.json'): S = [dict(reel=dict(s, cut=1)) for s in json.load(open(sys.argv[1] + '/film.json'))['shots']]  # stop-motion film: shots may also have hits: [[second, chop|whistle|stir|clink]]
else: S = json.load(open(sys.argv[1] + '/post.json'))['slides']
SR = 44100; R = np.random.default_rng(7)
T = sum(s['reel']['sec'] for s in S); N = int(T * SR); out = np.zeros((N, 2))
def add(x, t, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]
    if len(x): out[i:i + len(x), 0] += x * g * (1 - max(0, pan)); out[i:i + len(x), 1] += x * g * (1 + min(0, pan))
def band(x, lo, hi):
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / SR); f *= np.clip((q - lo) / (lo * .3 + 1), 0, 1) * np.clip((hi - q) / (hi * .3), 0, 1); return np.fft.irfft(f, len(x))
def env(n, a, r): e = np.ones(n); a, r = int(a * SR), int(r * SR); e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r); return e
def pluck(f, sec=1.6, soft=.5):
    n = int(sec * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0002 * k * k)) * np.exp(-t * (2.2 + 1.5 * k)) / k ** 1.5 for k in range(1, 7)); return x * np.minimum(1, t / .004) * soft
def thum(f=82, sec=.35): t = np.arange(int(sec * SR)) / SR; return np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 11)
def tak(): n = int(.09 * SR); t = np.arange(n) / SR; return band(R.normal(size=n), 900, 5200) * np.exp(-t * 60) * .8 + np.sin(2 * np.pi * 420 * t) * np.exp(-t * 55) * .4
beat = 60 / 100; sc = [0, 2, 4, 7, 9, 12, 14, 16]; base = 293.66
bars = [[0, 2, 3, 5, 4, 3, 2, 3], [2, 3, 4, 5, 7, 5, 4, 3], [4, 3, 2, 3, 1, 2, 0, 1], [3, 4, 5, 4, 3, 2, 1, 0]]; low = [0, 4, 9, 7]
t = 0; b = 0
TUNE = os.environ.get('TUNE', '1') != '0'  # TUNE=0: only the kitchen sounds, for music added in the Instagram app
while TUNE and t < T - .4:
    k = b // 8; j = b % 8; v = 1.0 if j % 4 == 0 else .72
    if not (k % 4 == 3 and j in (6,)): add(pluck(base * 2 ** (sc[bars[k % 4][j]] / 12), soft=.30 * v), t, pan=.18 * (-1) ** b)
    if j in (0, 4): add(pluck(base / 2 * 2 ** ((low[k % 4] - (12 if low[k % 4] > 7 else 0)) / 12), 2.2, .34), t)
    if j in (0, 3, 4): add(thum(), t, .42 if j != 3 else .26)
    if j in (2, 6): add(tak(), t, .20)
    if b > 15 and j % 2: add(tak()[:1800], t + beat / 4, .06, .3)
    t += beat / 2; b += 1
fade = np.ones(N); m = int(1.6 * SR); fade[-m:] = np.linspace(1, 0, m) ** 1.5; out *= fade[:, None] * .8
t = 0
for i, s in enumerate(S):
    r = s['reel']; n = int(r['sec'] * SR); k = r.get('sound', '')
    if i and not r.get('cut'): w = int(.34 * SR); add(band(R.normal(size=w), 500, 4200) * np.sin(np.linspace(0, np.pi, w)) ** 2, t - .03, .075)
    for q in range(len(s.get('tiles', []))): p = int(.07 * SR); u = np.arange(p) / SR; add(np.sin(2 * np.pi * (520 + 26 * q) * u) * np.exp(-u * 60), t + .36 + .12 * q, .13)
    if k == 'whistle':
        w = int(1.7 * SR); u = np.arange(w) / SR; x = band(R.normal(size=w), 1800, 7500) * .5 + np.sin(2 * np.pi * np.cumsum(1950 + 60 * np.sin(2 * np.pi * 27 * u) + 90 * np.minimum(1, u * 3)) / SR) * .30; add(x * env(w, .18, .5), t + .75, .20)
    if k in ('sizzle', 'boil', 'pour'):
        x = band(R.normal(size=n), *dict(sizzle=(2600, 9500), boil=(180, 900), pour=(700, 3800))[k]); c = np.repeat(R.random(n // 400 + 1) ** (6 if k == 'sizzle' else 2), 400)[:n]; add(x * (.35 + c) * env(n, .25, .35), t, dict(sizzle=.10, boil=.22, pour=.10)[k])
        if k == 'sizzle':
            for _ in range(int(r['sec'] * 9)): p = int(.012 * SR); add(R.normal(size=p) * np.exp(-np.arange(p) / 90), t + .3 + R.random() * (r['sec'] - .6), .10 * R.random(), R.random() - .5)
    for q, h in r.get('hits', []):
        if h == 'chop': w = int(.11 * SR); u = np.arange(w) / SR; add(np.sin(2 * np.pi * 330 * u) * np.exp(-u * 70) + band(R.normal(size=w), 800, 4200) * np.exp(-u * 95), t + q, .34)
        if h == 'clink': w = int(.5 * SR); u = np.arange(w) / SR; add(sum(np.sin(2 * np.pi * f * u) * np.exp(-u * v) for f, v in ((2140, 11), (3390, 15), (5120, 22))), t + q, .045, .2)
        if h == 'stir': w = int(.32 * SR); add(band(R.normal(size=w), 1100, 5200) * np.sin(np.linspace(0, np.pi, w)) ** 1.5, t + q, .055, -.2)
        if h == 'whistle': w = int(.52 * SR); u = np.arange(w) / SR; add((band(R.normal(size=w), 1800, 7500) * .5 + np.sin(2 * np.pi * np.cumsum(1950 + 60 * np.sin(2 * np.pi * 27 * u) + 90 * np.minimum(1, u * 6)) / SR) * .3) * env(w, .06, .2), t + q, .19)
    t += r['sec']
out = np.tanh(out / np.abs(out).max() * 1.15) * (.86 if TUNE else .5)
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close(); print(round(T, 2), 's, rms', round(float(np.sqrt((out ** 2).mean())), 3))
