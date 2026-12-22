#!/usr/bin/env python3
"""meme-poster: a small MCP server that posts to Instagram with Meta's official API.

No third-party packages. It never stores or prints an access token. In a Claude
cloud session the network adds the token to requests. Elsewhere, set IG_TOKEN.
"""
import hashlib, json, os, re, struct, sys, time, uuid
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(os.environ.get("MEME_POSTER_HOME", Path(__file__).resolve().parent))
VERSION = os.environ.get("IG_API_VERSION", "")  # empty = the app's default version
HOSTS = {"graph.instagram.com", "graph.facebook.com"}
WAIT = float(os.environ.get("IG_POLL_SECONDS", "3"))
TRIES = int(os.environ.get("IG_POLL_TRIES", "30"))


class Problem(Exception):
    pass


def config():
    return json.loads((ROOT / "accounts.json").read_text())


def account(name):
    a = config()["accounts"].get(name)
    if not a:
        raise Problem(f"No account called '{name}'. Known: {', '.join(config()['accounts'])}")
    if a["host"] not in HOSTS:
        raise Problem(f"Host {a['host']} is not an Instagram API host.")
    return a


def api(acc, method, path, **params):
    base = os.environ.get("IG_TEST_BASE") or f"https://{acc['host']}"
    url = "/".join(p for p in (base, VERSION, path) if p)
    data = urllib.parse.urlencode(params)
    headers = {"User-Agent": "meme-poster/1.0"}
    if os.environ.get("IG_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["IG_TOKEN"]
    if method == "GET":
        req = urllib.request.Request(url + ("?" + data if data else ""), headers=headers)
    else:
        req = urllib.request.Request(url, data=data.encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read())["error"]
            msg = err.get("error_user_msg") or err.get("message")
            raise Problem(f"Instagram refused ({e.code}, code {err.get('code')}): {msg}")
        except (ValueError, KeyError, TypeError):
            raise Problem(f"Instagram refused with HTTP {e.code}.")


def jpeg_size(path):
    b = path.read_bytes()
    if b[:2] != b"\xff\xd8":
        raise Problem(f"{path.name} is not a JPEG. Instagram accepts only JPEG.")
    if len(b) > 8 * 1024 * 1024:
        raise Problem(f"{path.name} is over 8 MB.")
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        k = b[i + 1]
        if 0xC0 <= k <= 0xCF and k not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        if k == 0xFF:
            i += 1
        elif k == 0x01 or 0xD0 <= k <= 0xD9:
            i += 2
        else:
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    raise Problem(f"Could not read the size of {path.name}.")


def draft_path(draft_id):
    if not re.fullmatch(r"[0-9a-f]{12}", draft_id or ""):
        raise Problem("That is not a draft id.")
    p = ROOT / "drafts" / f"{draft_id}.json"
    return p


def load(draft_id):
    p = draft_path(draft_id)
    if not p.exists():
        raise Problem("No draft with that id.")
    return json.loads(p.read_text())


def save(d):
    (ROOT / "drafts").mkdir(exist_ok=True)
    p = draft_path(d["draft_id"])
    t = p.with_suffix(".tmp")
    t.write_text(json.dumps(d, indent=2, ensure_ascii=False))
    t.replace(p)


def file_hash(rel):
    return hashlib.sha256((ROOT / "media" / rel).read_bytes()).hexdigest()


def revision(d):
    key = [d["account"], d["caption"], [[f, file_hash(f)] for f in d["images"]]]
    return hashlib.sha256(json.dumps(key).encode()).hexdigest()[:10]


def media_url(rel):
    base = config().get("media_base_url", "").rstrip("/")
    if not base:
        raise Problem("media_base_url is not set in accounts.json yet.")
    return base + "/" + urllib.parse.quote(rel)


def check_public(rel):
    """The picture online must be the very file that was approved."""
    url = media_url(rel)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "meme-poster/1.0"}), timeout=40) as r:
            body, kind = r.read(9 * 1024 * 1024), r.headers.get_content_type()
    except urllib.error.URLError as e:
        raise Problem(f"{rel} is not public yet ({getattr(e, 'code', e.reason)}). Push it first.")
    if kind != "image/jpeg":
        raise Problem(f"{rel} is served as {kind}, not image/jpeg.")
    if hashlib.sha256(body).hexdigest() != file_hash(rel):
        raise Problem(f"The online copy of {rel} differs from the approved file. Push it, wait a few minutes, retry.")


# ---- tools ----

def list_accounts():
    return config()["accounts"]


def check_account(account_name):
    a = account(account_name)
    me = api(a, "GET", a["ig_id"], fields="username")
    if me.get("username") != a["username"]:
        raise Problem(f"The access key belongs to @{me.get('username')}, not @{a['username']}.")
    return {"connected": True, "username": me["username"]}


def find_accounts():
    """Facebook keys only: the Instagram pages this key can reach. Asks for no page tokens."""
    out, after = [], {}
    while True:
        r = api({"host": "graph.facebook.com"}, "GET", "me/accounts",
                fields="name,instagram_business_account{id,username}", limit=100, **after)
        for p in r.get("data", []):
            ig = p.get("instagram_business_account") or {}
            out.append({"facebook_page": p.get("name"), "ig_id": ig.get("id"), "username": ig.get("username")})
        cursor = r.get("paging", {}).get("cursors", {}).get("after")
        if not r.get("paging", {}).get("next") or not cursor:
            return out
        after = {"after": cursor}


def create_draft(account_name, caption, images):
    account(account_name)
    if not isinstance(images, list) or not 1 <= len(images) <= 20:
        raise Problem("A post needs 1 to 20 pictures.")
    if len(caption) > 2200:
        raise Problem(f"The caption has {len(caption)} characters. The limit is 2200.")
    if len(re.findall(r"#\w+", caption)) > 30:
        raise Problem("Instagram allows 30 hashtags at most.")
    media, info = (ROOT / "media").resolve(), []
    for rel in images:
        p = (media / rel).resolve()
        if media not in p.parents or not p.is_file():
            raise Problem(f"{rel} is not a file in media/.")
        w, h = jpeg_size(p)
        if not 0.795 <= w / h <= 1.915:
            raise Problem(f"{rel} is {w}x{h}. Use a shape between 4:5 and 1.91:1.")
        info.append(f"{w}x{h}")
    d = {"draft_id": uuid.uuid4().hex[:12], "account": account_name, "caption": caption,
         "images": images, "sizes": info, "status": "draft"}
    d["revision"] = revision(d)
    save(d)
    return {**d, "next": "Show this draft to the owner. Publish only after they approve it."}


def show_draft(draft_id):
    return load(draft_id)


def wait_ready(a, cid):
    for _ in range(TRIES):
        s = api(a, "GET", cid, fields="status_code,status")
        if s.get("status_code") == "FINISHED":
            return
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise Problem(f"Instagram could not prepare a picture: {s.get('status')}")
        time.sleep(WAIT)
    raise Problem("Instagram is still preparing the pictures. Nothing was posted. Try again later.")


def publish_draft(draft_id, revision_seen, owner_approved):
    d = load(draft_id)
    if owner_approved is not True:
        raise Problem("The owner has not approved this draft.")
    if d["status"] == "published":
        return d
    if d["status"] in ("publishing", "unknown"):
        raise Problem("An earlier attempt may have gone live. Check with recent_posts. It is not sent again, to avoid a double post.")
    if not revision_seen == d["revision"] == revision(d):
        raise Problem("The draft or its pictures changed after approval. Make a new draft and show it again.")
    a = account(d["account"])
    check_account(d["account"])
    for rel in d["images"]:
        check_public(rel)
    ig = a["ig_id"]
    if len(d["images"]) == 1:
        cid = api(a, "POST", f"{ig}/media", image_url=media_url(d["images"][0]), caption=d["caption"])["id"]
    else:
        kids = [api(a, "POST", f"{ig}/media", image_url=media_url(r), is_carousel_item="true")["id"] for r in d["images"]]
        for k in kids:
            wait_ready(a, k)
        cid = api(a, "POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(kids), caption=d["caption"])["id"]
    wait_ready(a, cid)
    d["status"] = "publishing"
    save(d)
    try:
        d["post_id"] = api(a, "POST", f"{ig}/media_publish", creation_id=cid)["id"]
    except Problem as e:
        # A 4xx is a clear refusal. A 5xx leaves the result open.
        d["status"] = "draft" if re.search(r"\(4\d\d,|HTTP 4\d\d", str(e)) else "unknown"
        save(d)
        raise
    except Exception:
        d["status"] = "unknown"
        save(d)
        raise Problem("The connection broke while posting. Check recent_posts before doing anything else.")
    d["status"] = "published"
    save(d)
    try:
        d["link"] = api(a, "GET", d["post_id"], fields="permalink").get("permalink")
        save(d)
    except Exception:
        d["note"] = "Published, but the link could not be read."
    return d


def recent_posts(account_name, limit=5):
    a = account(account_name)
    return api(a, "GET", f"{a['ig_id']}/media", limit=max(1, min(int(limit), 25)),
               fields="id,caption,permalink,timestamp,like_count,comments_count")


S, I, B = {"type": "string"}, {"type": "integer"}, {"type": "boolean"}
ACC = {"account_name": {**S, "description": "A key from accounts.json, such as cooking"}}
TOOLS = {
    "list_accounts": (list_accounts, "List the Instagram pages this server knows.", {}, []),
    "check_account": (check_account, "Check that the access key works and belongs to the right page.", ACC, ["account_name"]),
    "find_accounts": (find_accounts, "With a Facebook key (starts with EAA): list linked Instagram pages and their ids for accounts.json.", {}, []),
    "create_draft": (create_draft, "Check and save a post as a draft. Does not post.",
                     {**ACC, "caption": S, "images": {"type": "array", "items": S, "description": "JPEG paths inside media/, in swipe order"}},
                     ["account_name", "caption", "images"]),
    "show_draft": (show_draft, "Read a saved draft and its status.", {"draft_id": S}, ["draft_id"]),
    "publish_draft": (publish_draft, "Post a draft publicly. Only after the owner has seen this exact draft and said yes.",
                      {"draft_id": S, "revision_seen": S, "owner_approved": B}, ["draft_id", "revision_seen", "owner_approved"]),
    "recent_posts": (recent_posts, "List a page's latest posts with likes and comments.", {**ACC, "limit": I}, ["account_name"]),
}


def handle(m):
    method = m.get("method")
    if method == "initialize":
        return {"protocolVersion": m.get("params", {}).get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "meme-poster", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": n, "description": t[1], "inputSchema":
                {"type": "object", "properties": t[2], "required": t[3], "additionalProperties": False}} for n, t in TOOLS.items()]}
    if method == "tools/call":
        p = m.get("params", {})
        try:
            if p.get("name") not in TOOLS:
                raise Problem("Unknown tool.")
            out, bad = TOOLS[p["name"]][0](**(p.get("arguments") or {})), False
        except Problem as e:
            out, bad = str(e), True
        except Exception as e:
            out, bad = f"{type(e).__name__}: {e}", True
        text = out if isinstance(out, str) else json.dumps(out, indent=2, ensure_ascii=False)
        return {"content": [{"type": "text", "text": text}], "isError": bad}
    raise KeyError(method)


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if "id" not in m:
            continue
        r = {"jsonrpc": "2.0", "id": m["id"]}
        try:
            r["result"] = handle(m)
        except KeyError:
            r["error"] = {"code": -32601, "message": "Method not found"}
        print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
