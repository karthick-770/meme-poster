#!/usr/bin/env python3
"""Build one finance carousel (1080x1350) from a JSON spec.

    python3 finance/make.py post.json --out DIR --account CLOUDFLARE_ACCOUNT_ID

spec: {"accent": "gold|mint|coral", "slides": [ {type, head, body, ...} ]}
  type "cover"/"pic": "prompt" (3D scene or object picture); "character": true puts character.jpg in it and optional "lift" (px to move it up)
  type "photo": "file": a full-slide picture; licensed real photos need "credit" (printed on the slide); "lift" moves it up
  type "rows":   "rows": [[label, value], ...]      last row is highlighted
  type "bars":   "bars": [[label, number, shown], ...]
  type "versus": "sides": [[title, subtitle], [title, subtitle]]
  type "explain": "body": list of short paragraphs, "like": an everyday comparison shown in a box
  type "last":   "source": small print
*word* in "head" takes the accent colour. The Cloudflare key is added by the environment.
"""
import argparse, base64, io, json, subprocess, tarfile, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H, M = 1080, 1350, 70
BG, WHITE, BODY, DIM = (8, 10, 14), (255, 255, 255), (212, 216, 222), (150, 156, 166)
PANEL, LINE = (20, 24, 31), (48, 54, 64)
ACCENT = {"gold": (242, 196, 100), "mint": (61, 245, 160), "coral": (240, 140, 120)}
MODEL = "@cf/black-forest-labs/flux-2-klein-4b"
TAIL = (" The whole subject sits high in the frame, within the top 60 percent; the bottom 40 percent is"
        " empty deep shadow. Photorealistic, razor sharp. No text, no logos.")


def anton(out):
    path = out / "anton.woff"
    if not path.exists():
        data = urllib.request.urlopen("https://registry.npmjs.org/@fontsource/anton/-/anton-5.0.0.tgz").read()
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            path.write_bytes(tar.extractfile("package/files/anton-latin-400-normal.woff").read())
    return str(path)


def inter(size, weight="Medium"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf", size)


def picture(prompt, path, account, character=False):
    if not path.exists():
        url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{MODEL}"
        ref = []
        if character:
            prompt = "The same character as in the reference image, same face, moustache, glasses, clothes and 3D style. " + prompt
            ref = ["-F", f"input_image_0=@{Path(__file__).parent / 'character.jpg'}"]
        res = subprocess.run(["curl", "-sS", "-m", "150", url, *ref, "--form-string", "prompt=" + prompt + TAIL,
                              "--form-string", "width=1088", "--form-string", "height=1360"],
                             capture_output=True, text=True, check=True)
        data = json.loads(res.stdout)
        if not data.get("success"):
            raise SystemExit(f"picture failed: {data.get('errors')}")
        Image.open(io.BytesIO(base64.b64decode(data["result"]["image"]))).convert("RGB").save(path)
    return Image.open(path)


def logo():
    big = Image.new("RGBA", (416, 416))
    d = ImageDraw.Draw(big)
    d.ellipse((0, 0, 415, 415), fill=(16, 16, 18), outline=(60, 62, 68), width=4)
    d.text((190, 216), "k", font=inter(270, "SemiBold"), fill=WHITE, anchor="mm")
    d.ellipse((268, 92, 312, 136), fill=(235, 60, 60))
    return big.resize((104, 104), Image.LANCZOS)


class Slide:
    def __init__(self, font, accent):
        self.font, self.accent = font, accent

    def head_fonts(self, size):
        return ImageFont.truetype(self.font, size), inter(int(size * .86), "ExtraBold")

    @staticmethod
    def length(text, font, rupee):  # Anton has no rupee sign, so Inter draws it
        return sum((rupee.getlength("₹") if i else 0) + font.getlength(p) for i, p in enumerate(text.split("₹")))

    def write(self, d, x, y, text, size, colour, centre=False):
        font, rupee = self.head_fonts(size)
        if centre:
            x -= self.length(text, font, rupee) / 2
        for i, part in enumerate(text.split("₹")):
            if i:
                d.text((x, y), "₹", font=rupee, fill=colour, anchor="ls")
                x += rupee.getlength("₹")
            d.text((x, y), part, font=font, fill=colour, anchor="ls")
            x += font.getlength(part)

    def wrap(self, text, font, rupee, width):
        words, hi = [], False
        for token in text.split():
            hi = hi or token.startswith("*")
            words.append((token.strip("*").replace("*", ""), hi))
            if "*" in token[1:]:
                hi = False

        def fill(limit):
            lines = [[]]
            for word in words:
                trial = " ".join(w for w, _ in lines[-1] + [word])
                if lines[-1] and self.length(trial, font, rupee) > limit:
                    lines.append([])
                lines[-1].append(word)
            return lines

        limit = width
        while limit > 300 and len(fill(limit - 10)) == len(fill(width)):
            limit -= 10  # balance the lines
        return fill(limit)

    def layout(self, head, body, size):
        font, rupee = self.head_fonts(size)
        heads = self.wrap(head, font, rupee, W - 2 * M)
        bf = inter(40)
        bodies = self.wrap(body, bf, bf, W - 2 * M) if body else []
        top = H - 115 - len(heads) * int(size * 1.18) - (len(bodies) * 56 + 24 if bodies else 0)
        return heads, bodies, top

    def text(self, im, head, body, size, y=None):
        d = ImageDraw.Draw(im)
        font, rupee = self.head_fonts(size)
        heads, bodies, top = self.layout(head, body, size)
        y = top if y is None else y
        for line in heads:
            x = (W - self.length(" ".join(w for w, _ in line), font, rupee)) / 2
            for word, hi in line:
                self.write(d, x, y + size * 1.02, word, size, self.accent if hi else WHITE)
                x += self.length(word + " ", font, rupee)
            y += int(size * 1.18)
        y += 24
        for line in bodies:
            d.text((W / 2, y), " ".join(w for w, _ in line), font=inter(40), fill=BODY, anchor="ma")
            y += 56

    def card(self, im, spec, top, bottom):
        d = ImageDraw.Draw(im)
        if spec["type"] == "rows":
            rows = spec["rows"]
            d.rounded_rectangle((150, top, 930, bottom), 22, fill=PANEL, outline=LINE, width=2)
            step = (bottom - top - 60) / len(rows)
            for i, (label, value) in enumerate(rows):
                y, last = top + 30 + step * (i + .5), i == len(rows) - 1
                if last:
                    d.line((195, y - step / 2, 885, y - step / 2), fill=self.accent, width=3)
                d.text((200, y), label, font=inter(40, "Bold" if last else "Medium"), fill=WHITE if last else BODY, anchor="lm")
                size = 84 if last else 62
                font, rupee = self.head_fonts(size)
                self.write(d, 880 - self.length(value, font, rupee), y + size * .42, value, size, self.accent if last else WHITE)
        elif spec["type"] == "bars":
            bars = spec["bars"]
            gap, width = 30, min(150, (900 - 30 * (len(bars) - 1)) // len(bars))
            x = (W - len(bars) * width - (len(bars) - 1) * gap) / 2
            peak = max(number for _, number, _ in bars)
            for i, (label, number, shown) in enumerate(bars):
                height = (bottom - top - 150) * number / peak
                colour = self.accent if i == len(bars) - 1 else (120, 112, 100)
                d.rounded_rectangle((x, bottom - 50 - height, x + width, bottom - 50), 10, fill=colour)
                self.write(d, x + width / 2, bottom - 68 - height, shown, 50, WHITE, centre=True)
                d.text((x + width / 2, bottom - 36), label, font=inter(28, "SemiBold"), fill=BODY, anchor="ma")
                x += width + gap
        elif spec["type"] == "versus":
            for i, (title, sub) in enumerate(spec["sides"]):
                cx = 315 if i == 0 else 765
                d.rounded_rectangle((cx - 195, top + 40, cx + 195, bottom - 20), 24, fill=PANEL,
                                    outline=self.accent if i == 0 else WHITE, width=4)
                mid = (top + bottom) / 2
                self.write(d, cx, mid, title, 66, WHITE, centre=True)
                d.text((cx, mid + 30), sub, font=inter(30, "Bold"), fill=BODY, anchor="ma")
        else:
            raise SystemExit("unknown slide type " + spec["type"])


def explain(slide, im, spec):
    """A reading slide: headline, short paragraphs, then an everyday comparison in a box."""
    d = ImageDraw.Draw(im)
    size = spec.get("size", 84)
    font, rupee = slide.head_fonts(size)
    bf, lf = inter(spec.get("text", 42)), inter(40, "SemiBold")
    lh = int(bf.size * 1.42)
    heads = slide.wrap(spec["head"], font, rupee, W - 2 * M)
    paras = [slide.wrap(t, bf, bf, W - 2 * M) for t in spec["body"]]
    like = slide.wrap(spec["like"], lf, lf, W - 2 * M - 80) if spec.get("like") else []
    total = len(heads) * int(size * 1.18) + sum(len(p) * lh + 34 for p in paras) + (len(like) * 58 + 150 if like else 0)
    if total > H - 300:
        raise SystemExit("too much text for one slide: " + spec["head"])
    y = 180 + (H - 300 - total) // 2
    for line in heads:
        x = M
        for word, hi in line:
            slide.write(d, x, y + size * 1.02, word, size, slide.accent if hi else WHITE)
            x += slide.length(word + " ", font, rupee)
        y += int(size * 1.18)
    for para in paras:
        y += 34
        for line in para:
            d.text((M, y), " ".join(w for w, _ in line), font=bf, fill=BODY)
            y += lh
    if like:
        y += 44
        d.rounded_rectangle((M, y, W - M, y + len(like) * 58 + 106), 22, fill=PANEL, outline=LINE, width=2)
        d.text((M + 40, y + 30), "THINK OF IT LIKE THIS", font=inter(28, "Bold"), fill=slide.accent)
        y += 82
        for line in like:
            d.text((M + 40, y), " ".join(w for w, _ in line), font=lf, fill=WHITE)
            y += 58


def fade(im, start, length):
    mask = Image.new("L", (1, H))
    for y in range(H):
        mask.putpixel((0, y), int(255 * min(max((y - start) / length, 0), 1)))
    im.paste(BG, (0, 0), mask.resize((W, H)))


def wide(im, photo, top=280):
    """A landscape picture, whole and only shrunk; its top edge is stretched upward and the bottom fades out."""
    sharp = photo.resize((W, round(photo.height * W / photo.width)), Image.LANCZOS)
    sky = sharp.crop((0, 0, W, 6)).resize((W, 1)).filter(ImageFilter.GaussianBlur(25)).resize((W, top + 60))
    im.paste(sky, (0, 0))
    mask = Image.new("L", (1, sharp.height))
    for y in range(sharp.height):
        mask.putpixel((0, y), int(255 * max(min(y / 60, (sharp.height - y) / 230, 1), 0)))
    im.paste(sharp, (0, top), mask.resize(sharp.size))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--account", default="")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(Path(args.spec).read_text())
    accent = ACCENT[spec["accent"]]
    slide = Slide(anton(out), accent)
    mark = logo()
    total = len(spec["slides"])
    for n, s in enumerate(spec["slides"], 1):
        kind = s["type"]
        head, body, size = s.get("head", ""), s.get("body", ""), s.get("size", 96)
        im = Image.new("RGB", (W, H), BG)
        if kind == "last":
            head = head or "*SAVE* THIS. *FOLLOW* TO SEE WHERE YOUR PAISA GOES."
            slide.text(im, head, body or "Education only, not financial advice.", 104, y=430)
            d, f, y = ImageDraw.Draw(im), inter(26, "Regular"), 1080
            for line in slide.wrap(s.get("source", ""), f, f, W - 2 * M - 60):
                d.text((W / 2, y), " ".join(w for w, _ in line), font=f, fill=DIM, anchor="ma")
                y += 38
        elif kind in ("cover", "pic"):
            im.paste(picture(s["prompt"], out / f"pic-{n}.png", args.account, s.get("character", False)), (-4, -5 - s.get("lift", 0)))
            top = slide.layout(head, body, size)[2]
            fade(im, top - 200, 240)
            slide.text(im, head, body, size)
        elif kind == "photo":
            photo = Image.open(s["file"]).convert("RGB")
            if photo.width < W:  # enlarging is what made the pixelated set
                raise SystemExit(f"slide {n}: photo is {photo.width} wide, needs at least {W}")
            if photo.height >= H:
                im.paste(ImageOps.fit(photo, (W, H), Image.LANCZOS), (0, -s.get("lift", 0)))
            else:
                wide(im, photo)
            top = slide.layout(head, body, size)[2]
            fade(im, top - 200, 240)
            slide.text(im, head, body, size)
            if s.get("credit"):
                ImageDraw.Draw(im).text((M, 90), "Photo: " + s["credit"], font=inter(22), fill=WHITE,
                                    anchor="lm", stroke_width=2, stroke_fill=BG)
        elif kind == "explain":
            explain(slide, im, s)
        else:
            top = slide.layout(head, body, size)[2]
            slide.card(im, s, 190, top - 50)
            slide.text(im, head, body, size)
        d = ImageDraw.Draw(im)
        d.text((M, H - 60), "@paisa.gone.where", font=inter(28, "SemiBold"), fill=(170, 176, 184), anchor="lm")
        if n < total:
            d.text((W - M, H - 60), "SWIPE  →", font=inter(28, "Bold"), fill=accent, anchor="rm")
        im.paste(mark, (W - M - 104, 48), mark)
        im.save(out / f"{n}.jpg", quality=95, subsampling=0)
    sheet = Image.new("RGB", (3 * 550 + 10, ((total + 2) // 3) * 685 + 10), (70, 70, 70))
    for i in range(total):
        sheet.paste(Image.open(out / f"{i + 1}.jpg").resize((540, 675), Image.LANCZOS), (10 + i % 3 * 550, 10 + i // 3 * 685))
    sheet.save(out / "overview.jpg", quality=92)
    print(f"{total} slides in {out}")


if __name__ == "__main__":
    main()
