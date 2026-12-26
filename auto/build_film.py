"""Stop-motion reel (1080x1920, 30 fps) from several drawn poses of each scene. No slides, no banners.
python3 auto/build_film.py DIR prep              line the poses up, lock the background, make in-between frames (needs opencv + RIFE, see DAILY.md)
python3 auto/build_film.py DIR frames [i n]      draw every frame (part i of n) into DIR/frames;   AT=1.2,8 draws only those seconds into DIR/test
Every movement runs one way: a pose is on screen once and never comes back (the builder refuses repeats). Each video frame is its own picture.
DIR/film.json: {poses: folder with SCENE_KEY.png, base: folder and prefix of SCENE.jpg (pose 0), shots: [{scene, sec, keys: "0 0a a ab b:2 c" (":2" = twice as slow to the next pose, "b=2" = rests there first), cam: [x,y,zoom, x,y,zoom], cap, top, steam: [x,y,power,width], food: [x,y,rx,ry], stream: [x0,y0,x1,y1], jet: [x0,y0,x1,y1], clear: pose without steam, puff: [seconds of each whistle]}]}"""
import cv2, json, os, shutil, subprocess, sys, tempfile, numpy as np
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
D = sys.argv[1].rstrip('/'); F = json.load(open(D + '/film.json')); C = D + '/cache'; os.makedirs(C, exist_ok=True)
RIFE = os.environ.get('RIFE', '/opt/rife'); FPS = 30; W, H, PH, TOP = 1080, 1920, 1350, 180
base = lambda s: cv2.resize(cv2.imread(F['base'] + s + '.jpg'), (W, PH), interpolation=cv2.INTER_AREA)
pf = lambda s, k: f'{C}/{s}_{k}.png'

def align(b, f):
    g = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); o = cv2.SIFT_create(4000); k1, d1 = o.detectAndCompute(g(b), None); k2, d2 = o.detectAndCompute(g(f), None)
    m = [p for p, q in cv2.BFMatcher().knnMatch(d2, d1, k=2) if p.distance < .7 * q.distance]
    M, i = cv2.findHomography(np.float32([k2[p.queryIdx].pt for p in m]), np.float32([k1[p.trainIdx].pt for p in m]), cv2.RANSAC, 1.5)
    return cv2.warpPerspective(f, M, (W, PH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), int(i.sum())
K_ = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
def lock(b, w, near=None, free=None):  # same colour as pose 0, and only what really moved is taken from the new pose, so shelf, window and stove never flicker
    d = np.abs(b.astype(int) - w).max(2); q = d < 30; w = np.clip(w * (b[q].reshape(-1, 3).mean(0) / w[q].reshape(-1, 3).mean(0)), 0, 255)
    d = np.abs(b.astype(np.float32) - w.astype(np.float32)).max(2); core = (cv2.GaussianBlur(d, (0, 0), 7) > 34).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(core); core = np.r_[0, st[1:, 4] > 500].astype(np.uint8)[lab]
    m = (cv2.GaussianBlur(d, (0, 0), 2.2) > 17).astype(np.uint8) & cv2.dilate(core, K_(125))
    if near is not None: m &= near
    if free: x0, y0, x1, y1 = free; m[y0:y1, x0:x1] = 1  # falling water: always from the new pose
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, K_(31)), K_(15)); a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
    return (b * (1 - a) + w * a).astype('uint8'), m
def one(sk):  # poses with several letters lie between two others: nothing may move outside the area those two use
    s, k = sk; b = base(s)
    def save(i):  # unchanged poses keep their date, so their smoothing is not made again
        o = cv2.imread(pf(s, k)); (o is None or not np.array_equal(o, i)) and cv2.imwrite(pf(s, k), i)
    if k == '0': save(b); return s, k, 'base'
    near = None
    if len(k) > 1:
        u = cv2.morphologyEx(np.maximum.reduce([np.zeros((PH, W), np.uint8) if c == '0' else cv2.imread(f'{C}/{s}_{c}.mask.png', 0) for c in sorted(set(k))]), cv2.MORPH_CLOSE, K_(71)); near = np.zeros_like(u)
        for q in cv2.findContours(u, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]: cv2.fillConvexPoly(near, cv2.convexHull(q), 1)  # the whole sweep of an arm or a spoon
        near = cv2.dilate(near, K_(25))
    w, n = align(b, cv2.resize(cv2.imread(f"{F['poses']}/{s}_{k}.png"), (W, PH), interpolation=cv2.INTER_AREA)); w, m = lock(b, w, near, F.get('free', {}).get(s)); cv2.imwrite(f'{C}/{s}_{k}.mask.png', m); save(w); return s, k, n, round(float(m.mean()), 3)
def way(s):  # poses of a shot; the points (second, pose number) of its way; the steps between two poses, enough for a new picture in every video frame
    k, T, P, t = [], [], [], 0.
    for x in s['keys'].split():
        x, _, slow = x.partition(':'); x, _, stay = x.partition('='); T.append(t); P.append(len(k)); k.append(x)
        if stay: t += float(stay); T.append(t); P.append(len(k) - 1)
        t += float(slow or 1); end = float(slow or 1)
    t -= end; T = np.array(T) * (s['sec'] / t if t else 1); d = {m: b - a for a, b, m, n in zip(T, T[1:], P, P[1:]) if n != m}
    return tuple(k), T, np.array(P), [int(np.ceil(FPS * d[i] + .01)) for i in range(len(k) - 1)]
def smooth(s):  # all pictures between the poses of one shot; only the part of the scene that moves goes through RIFE, the rest is locked anyway
    k, T, P, M = way(s); o = f"{C}/flow_{s['scene']}_{k[0]}"; sign = json.dumps([k, M, [os.path.getmtime(pf(s['scene'], x)) for x in k]])
    if os.path.exists(o + '/sign') and open(o + '/sign').read() == sign: return s['scene'], 'ready'
    shutil.rmtree(o, ignore_errors=True); os.makedirs(o); I = [cv2.imread(pf(s['scene'], x)) for x in k]
    m = np.maximum.reduce([np.abs(i.astype(np.int16) - I[0]).max(2) for i in I]) > 2; ys, xs = np.where(m); x0, y0 = max(0, xs.min() - 24), max(0, ys.min() - 24)
    w, h = [-(-v // 64) * 64 for v in (min(W, xs.max() + 25) - x0, min(PH, ys.max() + 25) - y0)]  # sides must be a multiple of 64: the program skews other widths on the processor
    J = [cv2.copyMakeBorder(i, 0, 64, 0, 64, cv2.BORDER_REPLICATE)[y0:y0 + h, x0:x0 + w] for i in I]; h, w = J[0].shape[:2]; J = [cv2.copyMakeBorder(i, 0, -h % 64, 0, -w % 64, cv2.BORDER_REPLICATE) for i in J]
    def keep(n, q, g): f = I[n].copy(); y, x = min(PH - y0, h), min(W - x0, w); f[y0:y0 + y, x0:x0 + x] = g[:y, :x]; cv2.imwrite(f'{o}/{n:03d}_{q:03d}.jpg', f, [1, 95])
    keep(len(k) - 1, 0, J[-1]); a = 0
    while a < len(M):  # neighbours with the same number of steps go in one run
        b = a
        while b < len(M) and M[b] == M[a]: b += 1
        with tempfile.TemporaryDirectory() as t:
            os.makedirs(t + '/i'); os.makedirs(t + '/o')
            for n in range(a, b + 1): cv2.imwrite(f'{t}/i/{n:04d}.png', J[n])
            subprocess.run([RIFE + '/rife-ncnn-vulkan', '-g', '-1', '-j', '1:1:1', '-m', RIFE + '/rife-v4.6', '-n', str((b - a + 1) * M[a]), '-i', t + '/i', '-o', t + '/o', '-f', '%08d.png'], capture_output=True, cwd=RIFE)
            got = sorted(os.listdir(t + '/o')); assert len(got) == (b - a + 1) * M[a], (s['scene'], len(got))
            for n, g in enumerate(got[:(b - a) * M[a]]): keep(a + n // M[a], n % M[a], cv2.imread(f'{t}/o/{g}'))
        a = b
    open(o + '/sign', 'w').write(sign); return s['scene'], len(k), 'poses', sum(M), 'pictures', f'{w}x{h}'
def pick(s, t):  # the picture t seconds into the shot
    k, T, P, M = way(s); p = float(np.interp(t, T, P)); n = int(p); q = round((p - n) * M[n]) if n < len(M) else 0
    if n < len(M) and q == M[n]: n, q = n + 1, 0
    return f"{C}/flow_{s['scene']}_{k[0]}/{n:03d}_{q:03d}.jpg"
@lru_cache(10)
def canvas(f):  # wall above and counter below the picture
    i = cv2.imread(f); c = np.zeros((H, W, 3), np.uint8); c[TOP:TOP + PH] = i; c[:TOP] = cv2.resize(i[:80], (W, TOP), interpolation=cv2.INTER_CUBIC)[::-1]; ct = cv2.imread(D + '/counter.jpg'); ct = np.vstack([ct, ct[::-1]]); y = TOP + 1240; h = H - y; a = np.clip(np.arange(h) / 112, 0, 1)[:, None, None]
    lo = c[y:y + h].astype(np.float32); lo[TOP + PH - y:] = ct[TOP + PH - y:h]; c[y:y + h] = lo * (1 - a) + ct[:h] * a; return c
R = np.random.default_rng(3)
def cloud(h, w, s): x = cv2.GaussianBlur(np.tile(R.normal(size=(h, w)).astype(np.float32), (3, 3)), (0, 0), s)[h:2 * h, w:2 * w]; return (x - x.min()) / (x.max() - x.min())
FOG = np.clip(cloud(1024, 512, 34) * .6 + cloud(1024, 512, 14) * .4 - .36, 0, 1) * 2.4; N1, N2 = cloud(512, 512, 13) - .5, cloud(512, 512, 13) - .5
def steam(c, x, y, p, w, t):
    h = 640; y0 = max(0, int(y - h)); h = int(y) - y0; x0, x1 = max(0, int(x - 1.5 * w)), min(W, int(x + 1.5 * w)); Y, X = np.mgrid[y0:y0 + h, x0:x1].astype(np.float32); u = (y - Y) / 640
    a = np.exp(-(((X - x - 26 * np.sin(u * 5 + t * 1.3) * u) / (w * (.35 + .75 * u))) ** 2)) * np.clip(u * 9, 0, 1) * np.clip(1 - u, 0, 1) ** 1.3
    n = FOG[((Y + t * 210) % 1024).astype(int), ((X + 40 * np.sin(t * .7)) % 512).astype(int)]; a = np.clip(a * n * p, 0, .85)[..., None]
    r = c[y0:y0 + h, x0:x1].astype(np.float32); c[y0:y0 + h, x0:x1] = r + (np.float32([236, 243, 250]) - r) * a
def ripple(c, box, t, amp, vx, vy, NX, NY, ell):
    x0, y0, x1, y1 = [int(v) for v in box]; Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); u = (X - (x0 + x1) / 2) / ((x1 - x0) / 2); v = (Y - (y0 + y1) / 2) / ((y1 - y0) / 2)
    m = np.clip((1 - (u * u + v * v if ell else np.maximum(np.abs(u), np.abs(v)) ** 4)) * 2.4, 0, 1) * amp; i, j = ((Y * 1.7 - vy * t) % 512).astype(int), ((X - vx * t) % 512).astype(int)
    c[y0:y1, x0:x1] = cv2.remap(c, X + NX[i, j] * m, Y + NY[i, j] * m * (.8 if ell else 0), cv2.INTER_LINEAR)
def flame(c, t):  # the blue gas flame flickers
    r = c[900:1400].astype(np.float32); b, g, d = cv2.split(r); m = cv2.GaussianBlur(((b > 120) & (b > d * 1.7) & (b > g * 1.12)).astype(np.float32), (0, 0), 5)[..., None]
    m[:, 620:] = 0; k = .16 * np.sin(t * 31) + .12 * np.sin(t * 47 + 1) + .1 * np.sin(t * 13); c[900:1400] = np.clip(r * (1 + m * k) + m * np.float32([26, 14, 4]) * (1 + k), 0, 255)
ease = lambda x: x * x * (3 - 2 * x)
V = 1 - .30 * np.clip((np.hypot(*np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H))) - .72) / .7, 0, 1)[..., None].astype(np.float32)
V[:260] *= np.linspace(.62, 1, 260)[:, None, None]; V[1330:] *= np.clip(np.linspace(1, .55, H - 1330), 0, 1)[:, None, None]
@lru_cache(8)
def png(f): i = cv2.imread(f, -1).astype(np.float32); ys, xs = np.where(i[..., 3] > 0); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; return i[y0:y1, x0:x1], y0, x0
def put(o, f, a, dy=0):
    i, y, x = png(f); y = int(y + dy); r = o[y:y + i.shape[0], x:x + i.shape[1]]; q = i[..., 3:] / 255 * a; r[:] = r * (1 - q) + i[..., :3] * q
def draw(T):
    t = T; n = 0
    while n < len(F['shots']) - 1 and t >= F['shots'][n]['sec'] - 1e-6: t -= F['shots'][n]['sec']; n += 1
    s = F['shots'][n]; c = canvas(pick(s, t)).copy(); st = lambda v: v if isinstance(v[0], list) else [v]
    if 'food' in s: x, y, rx, ry = s['food']; ripple(c, (x - rx, y + TOP - ry, x + rx, y + TOP + ry), t, s.get('boil', 16), 30, 60, N1, N2, True)
    if 'stream' in s: x0, y0, x1, y1 = s['stream']; ripple(c, (x0, y0 + TOP, x1, y1 + TOP), t, 11, 0, 700, N1, N1, False)
    if 'jet' in s: 
        x0, y0, x1, y1 = [v + (TOP if q % 2 else 0) for q, v in enumerate(s['jet'])]; o = c[y0:y1, x0:x1].astype(np.float32); a = cv2.GaussianBlur(np.clip((o - canvas(pf(s['scene'], s['clear']))[y0:y1, x0:x1]).mean(2) / 26, 0, 1), (0, 0), 7)[..., None]
        ripple(c, (x0, y0, x1, y1), t, 42, 0, -640, N1, N1, False); n1 = c[y0:y1, x0:x1].astype(np.float32)
        if 'puff' in s: g = max(np.clip((t - q) / .12, 0, 1) * np.clip(1 - (t - q - .42) / .3, 0, 1) for q in s['puff']); n1 = canvas(pf(s['scene'], s['clear']))[y0:y1, x0:x1] * (1 - g) + n1 * g  # one jet for each whistle
        c[y0:y1, x0:x1] = o * (1 - a) + n1 * a  # steam from the whistle rushes up, the wall behind it stays still
    if s.get('fire', 1): flame(c, T)
    for x, y, p, w in st(s['steam']) if s.get('steam') else []: steam(c, x, y + TOP, p, w, T)
    a = s['cam']; e = t / s['sec']; e = ease(min(1, e / s.get('move', 1))); cx, cy, z = [a[i] + (a[i + 3] - a[i]) * e for i in range(3)]; cy += TOP
    cx += 3.2 * np.sin(T * 1.7) + 1.6 * np.sin(T * 3.9 + 1); cy += 2.6 * np.sin(T * 1.3 + 2) + 1.4 * np.sin(T * 4.3); z = max(z, 1.012)
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)
    o = cv2.warpAffine(c, np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); o = cv2.addWeighted(o, 1.35, cv2.GaussianBlur(o, (0, 0), 1.6), -.35, 0).astype(np.float32) * V
    put(o, f'{D}/text/name.png', .8)
    for j, (t0, t1) in enumerate(s['_cap']):
        if t0 <= t < t1: g = min(1, (t - t0) / .16) if (s['_n'] or j) else 1; put(o, f'{D}/text/{s['_n']}_{j}.png', g * min(1, max(0, (t1 - t) / .1)) if t1 < s['sec'] else g, 16 * (1 - g) ** 2)
    return np.clip(o, 0, 255).astype('uint8')
seen = set()
for i, s in enumerate(F['shots']):
    s['_n'] = i
    for k in way(s)[0]: assert (s['scene'], k) not in seen, f"pose {s['scene']} {k} is used twice"; seen.add((s['scene'], k))
if os.environ.get('ONLY'): F['shots'] = [s for s in F['shots'] if any(s['scene'].startswith(o) for o in os.environ['ONLY'].split(','))]  # quick test of a few scenes
for s in F['shots']:  # captions: [text, from second]; each stays until the next one
    b = [q[1] if len(q) > 1 else 0 for q in s.get('caps', [])] + [s['sec']]; s['_cap'] = list(zip(b, b[1:]))
if __name__ == '__main__':
    cv2.setNumThreads(1 if sys.argv[2] == 'frames' else 0)
    if sys.argv[2] == 'prep':
        J = {(s['scene'], c) for s in F['shots'] for k in way(s)[0] + ((s['clear'],) if 'clear' in s else ()) for c in ([k, *k] if len(k) > 1 else [k])}
        part = sys.argv[3] if len(sys.argv) > 3 else ''  # 'prep poses': only the line-up; 'prep smooth': only the pictures in between
        if part != 'smooth': [print(*r) for r in map(one, sorted(J, key=lambda j: (len(j[1]), j)))]
        if part == 'poses': sys.exit()
        with ThreadPoolExecutor(int(os.environ.get('JOBS', 4))) as ex: [print(*r, flush=True) for r in ex.map(smooth, F['shots'])]
    else:
        N = round(sum(s['sec'] for s in F['shots']) * FPS)
        if os.environ.get('AT'):
            os.makedirs(D + '/test', exist_ok=True); [cv2.imwrite(f'{D}/test/{float(a):06.2f}.jpg', draw(float(a)), [1, 92]) for a in os.environ['AT'].split(',')]; sys.exit()
        i, n = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1); os.makedirs(D + '/frames', exist_ok=True)
        for f in range(N * i // n, N * (i + 1) // n): cv2.imwrite(f'{D}/frames/{f:05d}.jpg', draw(f / FPS), [1, 95])
        print('frames', N)
