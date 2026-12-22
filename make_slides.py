#!/usr/bin/env python3
"""Make the slides of one case with OpenAI's image API.

python3 make_slides.py cases/NAME.json [--only 1,3] [--redo]

Slide 1 is made first and is the style reference for the others. Finished slides
are kept, so a second run makes only what is missing. Needs pillow. The key is
never stored here: the cloud network adds it, or set OPENAI_API_KEY.
"""
import argparse, base64, datetime, io, json, os, re, sys, urllib.error, urllib.request, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
from PIL import Image

ROOT = Path(os.environ.get("MEME_POSTER_HOME", Path(__file__).resolve().parent))
BASE = os.environ.get("OPENAI_TEST_BASE", "https://api.openai.com")
MODEL = os.environ.get("IMAGE_MODEL", "gpt-image-2.5-sunburst")
QUALITY = os.environ.get("IMAGE_QUALITY", "medium")
DAILY = int(os.environ.get("IMAGE_DAILY_LIMIT", "14"))
LEDGER, lock = ROOT / "drafts" / "image-use.json", Lock()


def reserve():
    """Count a picture before asking for it, so failures cannot run past the limit."""
    with lock:
        LEDGER.parent.mkdir(exist_ok=True)
        use = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
        day = datetime.date.today().isoformat()
        if use.get(day, 0) >= DAILY:
            raise RuntimeError(f"Daily limit of {DAILY} pictures reached.")
        use[day] = use.get(day, 0) + 1
        LEDGER.write_text(json.dumps(use))


def request(prompt, ref=None):
    reserve()
    f = {"model": MODEL, "prompt": prompt, "size": "1088x1360", "quality": QUALITY, "output_format": "png"}
    if ref is None:
        path, kind, body = "generations", "application/json", json.dumps(f).encode()
    else:
        b, path = uuid.uuid4().hex, "edits"
        body = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in f.items())
        body += f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="style.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode() + ref + f"\r\n--{b}--\r\n".encode()
        kind = "multipart/form-data; boundary=" + b
    h = {"Content-Type": kind, "User-Agent": "meme-poster/1.0"}
    if os.environ.get("OPENAI_API_KEY"):
        h["Authorization"] = "Bearer " + os.environ["OPENAI_API_KEY"]
    try:
        with urllib.request.urlopen(urllib.request.Request(f"{BASE}/v1/images/{path}", body, h), timeout=280) as r:
            out = json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read())["error"]["message"]
        except Exception:
            msg = "no details"
        raise RuntimeError(f"OpenAI refused ({e.code}): {re.sub(r'sk-[^ ]+', 'KEY', msg)}")
    return base64.b64decode(out["data"][0]["b64_json"]), out.get("usage", {})


def main():
    a = argparse.ArgumentParser()
    a.add_argument("case"); a.add_argument("--only"); a.add_argument("--redo", action="store_true")
    a = a.parse_args()
    case = json.loads(Path(a.case).read_text())
    if not re.fullmatch(r"[a-z0-9-]+", case["slug"]) or not 2 <= len(case["slides"]) <= 10:
        sys.exit("The case needs a simple slug and 2 to 10 slides.")
    n = len(case["slides"])
    want = [int(x) for x in a.only.split(",")] if a.only else list(range(1, n + 1))
    if not all(1 <= i <= n for i in want):
        sys.exit(f"Slides go from 1 to {n}.")
    out = ROOT / "media" / case["slug"]
    out.mkdir(parents=True, exist_ok=True)
    dest = lambda i: out / f"{i}.jpg"
    todo = [i for i in want if a.redo or not dest(i).exists()]
    total, failed = {}, []

    def make(i):
        ref = None if i == 1 else dest(1).read_bytes()
        p = f"Portrait 4:5 picture for an Instagram recipe carousel, slide {i} of {n}.\n\nLOOK\n{case['style']}\n\nTHIS SLIDE\n{case['slides'][i-1]}"
        if ref:
            p = "Use the attached picture only as the style reference: same lighting, lettering, header and toy investigators. Make a new scene and do not copy its words or layout.\n\n" + p
        raw, use = request(p, ref)
        im = Image.open(io.BytesIO(raw)).convert("RGB").resize((1080, 1350), Image.LANCZOS)
        tmp = dest(i).with_suffix(".tmp")
        im.save(tmp, "JPEG", quality=93)
        tmp.replace(dest(i))
        with lock:
            for k, v in use.items():
                if isinstance(v, int):
                    total[k] = total.get(k, 0) + v
        print(f"slide {i}: done", flush=True)

    def safe(i):
        try:
            make(i)
        except Exception as e:
            failed.append(i)
            print(f"slide {i}: FAILED: {e}", flush=True)

    if 1 in todo:
        safe(1)
        todo.remove(1)
    if not dest(1).exists():
        sys.exit("Slide 1 is needed first, as the style reference.")
    if 1 not in failed:
        with ThreadPoolExecutor(3) as ex:
            list(ex.map(safe, todo))
    print("tokens used:", json.dumps(total))
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
