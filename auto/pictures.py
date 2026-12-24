#!/usr/bin/env python3
"""Make the text-free pictures of one post with Cloudflare Workers AI (free daily allowance).

python3 auto/pictures.py auto/posts/NAME/post.json characters        first, the two toys on an empty table
python3 auto/pictures.py auto/posts/NAME/post.json 1:11 2:11 2:12    slide:seed, any number

The cloud network adds the access key. Set CF_ACCOUNT_ID (it is in the Notion post log, not here).
FLUX.2 klein 4B costs about 120 of the 10,000 free daily units per picture; the news page shares them.
Keep one post under 2,500 units (about 18 pictures). "look" in post.json replaces LOOK.
"""
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
LOOK = (" Realistic cinematic food photograph, portrait format, macro miniature photography. The food is huge and real."
        " The two people are tiny realistic miniature toy figurines, each appearing exactly once. Dark rustic wooden table,"
        " blurred dark kitchen with copper pots behind, warm golden side light, shallow depth of field."
        " Dark empty background in the top quarter, empty table at the bottom. No text, no letters.")


def make(prompt, out, refs=(), seed=11, w=896, h=1120):
    url = f"https://api.cloudflare.com/client/v4/accounts/{os.environ['CF_ACCOUNT_ID']}/ai/run/{MODEL}"
    cmd = ["curl", "-sS", "--max-time", "120", "-X", "POST", url]
    for k, v in (("prompt", prompt), ("width", w), ("height", h), ("seed", seed)):
        cmd += ["--form-string", f"{k}={v}"]
    for i, r in enumerate(refs):
        cmd += ["-F", f"input_image_{i}=@{r}"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    try:
        d = json.loads(raw)
        Path(out).write_bytes(base64.b64decode(d["result"]["image"]))
        return "ok"
    except Exception:
        return "FAILED " + raw[:300].decode("utf8", "replace")


def main():
    cfg = Path(sys.argv[1]); post = json.loads(cfg.read_text()); d = cfg.parent; (d / "raw").mkdir(exist_ok=True)
    if sys.argv[2:] == ["characters"]:
        p = (post["characters"] + " stand side by side on an empty dark wooden table, full bodies visible. No bowl, no food, no text." + LOOK)
        print("characters", make(p, d / "raw/characters.jpg", seed=post.get("character_seed", 5), w=768, h=768))
        im = Image.open(d / "raw/characters.jpg").convert("RGB"); im.thumbnail((512, 512)); im.save(d / "characters.jpg", quality=92)
        return
    def one(a):
        n, seed = map(int, a.split(":")); s = post["slides"][n - 1]
        refs = [d / "characters.jpg"] + [d / r for r in s.get("refs", [])]
        p = f"Using the two toy figurines from the reference image ({post['characters']}), make a new scene: {s['scene']}" + post.get("look", LOOK)
        return a, make(p, d / f"raw/{n}_{seed}.jpg", refs, seed)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, sys.argv[2:]):
            print(*r, flush=True)


if __name__ == "__main__":
    main()
