"""Named picture library for KARLH COOKS. python3 auto/assets.py : checks auto/assets/assets.json and redraws auto/assets/INDEX.jpg"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

PRIVATE = os.path.join(os.path.dirname(os.path.dirname(D)), 'drafts', 'assets')  # real people: ignored by git, never commit

def path(name):
    """File of a named asset, e.g. path('spice_star_anise'). Looks in the public library, then in the private one."""
    for d in (D, PRIVATE):
        j = os.path.join(d, 'assets.json')
        if os.path.exists(j) and name in (A := json.load(open(j))): return os.path.join(d, A[name]['file'])
    raise KeyError(name)

if __name__ == '__main__':
    A = json.load(open(os.path.join(D, 'assets.json')))
    files = {os.path.relpath(os.path.join(r, f), D) for r, _, fs in os.walk(D) for f in fs} - {'assets.json', 'INDEX.jpg'}
    bad = [n for n, a in A.items() if a['file'] not in files] + sorted(files - {a['file'] for a in A.values()})
    if bad: sys.exit(f'missing or unnamed: {bad}')
    C, W, H = 6, 300, 350
    im = Image.new('RGB', (C * W, -(-len(A) // C) * H), (246, 238, 218)); d = ImageDraw.Draw(im)
    f = ImageFont.load_default(17); g = ImageFont.load_default(15)
    for i, (n, a) in enumerate(A.items()):
        x, y = i % C * W, i // C * H
        im.paste(ImageOps.pad(Image.open(os.path.join(D, a['file'])).convert('RGB'), (W - 16, 284), color=(30, 18, 10)), (x + 8, y + 8))
        d.text((x + 10, y + 298), n, font=f, fill=(150, 30, 20)); d.text((x + 10, y + 321), a['label'][:38], font=g, fill=(40, 30, 20))
    im.save(os.path.join(D, 'INDEX.jpg'), quality=88); print(len(A), 'assets, index drawn')
