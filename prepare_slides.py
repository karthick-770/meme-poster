#!/usr/bin/env python3
"""Turn pictures from ChatGPT into Instagram slides: 1080x1350 JPEG, in the order given.

python3 prepare_slides.py SLUG picture1 picture2 ...
"""
import re, sys
from pathlib import Path
from PIL import Image, ImageOps

slug, files = sys.argv[1], sys.argv[2:]
if not re.fullmatch(r"[a-z0-9-]+", slug) or not 1 <= len(files) <= 20:
    sys.exit("Give a simple slug and 1 to 20 pictures.")
out = Path(__file__).resolve().parent / "media" / slug
out.mkdir(parents=True, exist_ok=True)
for i, f in enumerate(files, 1):
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    w, h = im.size
    lost = 1 - min((w / h) / 0.8, 0.8 / (w / h))
    ImageOps.fit(im, (1080, 1350), Image.LANCZOS).save(out / f"{i}.jpg", "JPEG", quality=93)
    note = f"  CHECK: {lost:.0%} cropped off" if lost > 0.02 else ""
    note += "  CHECK: small picture" if w < 1000 else ""
    print(f"{i}.jpg from {Path(f).name} ({w}x{h}){note}")
