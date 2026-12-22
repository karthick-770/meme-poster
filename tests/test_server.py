"""Runs the real server through the official MCP client against a fake Instagram."""
import asyncio, json, os, shutil, sys, tempfile, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent.parent
W = Path(tempfile.mkdtemp()); (W / "media").mkdir()
shutil.copy(HERE / "server.py", W)
calls, mode = [], {"publish": "ok", "user": "karlh.cooks", "status": "FINISHED"}

class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, o, code=200):
        b = json.dumps(o).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p.startswith("/pub/"):
            f = W / "media" / p[5:]
            if not f.exists(): return self.out({}, 404)
            self.send_response(200); self.send_header("Content-Type", "image/jpeg"); self.end_headers(); return self.wfile.write(f.read_bytes())
        if p == "/me/accounts":
            if "after=" in self.path: return self.out({"data": [{"name": "No IG"}]})
            return self.out({"data": [{"name": "Karlh", "instagram_business_account": {"id": "178", "username": "karlh.cooks"}}], "paging": {"cursors": {"after": "c"}, "next": "x"}})
        if p == "/me": return self.out({"username": mode["user"]})
        if "permalink" in self.path and "limit" not in self.path: return self.out({"permalink": "https://www.instagram.com/p/TEST/"})
        if "status_code" in self.path: return self.out({"status_code": mode["status"], "status": "x"})
        self.out({"data": []})
    def do_POST(self):
        b = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"])).decode()))
        calls.append((self.path, b))
        if self.path.endswith("media_publish"):
            if mode["publish"] == "drop": self.connection.close(); return
            if mode["publish"] == "refuse": return self.out({"error": {"code": 9, "message": "limit reached"}}, 400)
            if mode["publish"] == "500": return self.out({"error": {"code": 2, "message": "try later"}}, 500)
        self.out({"id": str(len(calls))})

srv = ThreadingHTTPServer(("127.0.0.1", 0), Fake); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_port}"
(W / "accounts.json").write_text(json.dumps({"media_base_url": base + "/pub", "accounts": {"cooking": {"username": "karlh.cooks", "ig_id": "me", "host": "graph.instagram.com"}}}))
for i in range(1, 7): Image.new("RGB", (1080, 1350), (i * 30, 0, 0)).save(W / "media" / f"{i}.jpg")
Image.new("RGB", (500, 1500)).save(W / "media" / "tall.jpg"); Image.new("RGB", (1080, 1350)).save(W / "media" / "x.png")
IM = [f"{i}.jpg" for i in range(1, 7)]
n = [0, 0]
def ok(name, c): n[not c] += 1; print("PASS" if c else "FAIL", name)

async def main():
    env = {**os.environ, "MEME_POSTER_HOME": str(W), "IG_TEST_BASE": base, "IG_POLL_SECONDS": "0.01", "IG_POLL_TRIES": "3", "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
    async with stdio_client(StdioServerParameters(command=sys.executable, args=[str(W / "server.py")], env=env)) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            async def t(name, **a):
                x = await s.call_tool(name, a); txt = x.content[0].text; bad = x.model_dump(by_alias=True)["isError"]
                return (bad, txt if bad else json.loads(txt))
            async def draft(**k): return (await t("create_draft", **{"account_name": "cooking", "caption": "½ cup 😂 #a", "images": IM, **k}))
            pub = lambda d, **k: t("publish_draft", **{"draft_id": d["draft_id"], "revision_seen": d["revision"], "owner_approved": True, **k})
            ok("tools listed", len((await s.list_tools()).tools) == 7)
            e, m = await t("find_accounts"); ok("Facebook key lists linked pages", not e and [x["ig_id"] for x in m] == ["178", None])
            e, d = await draft(); ok("draft saved, nothing sent", not e and not calls)
            e, m = await pub(d, owner_approved=False); ok("no approval refused", e and not calls)
            e, m = await pub(d, revision_seen="zzz"); ok("wrong revision refused", e and not calls)
            e, m = await pub(d)
            kids = calls[:6]
            ok("carousel published", not e and m["status"] == "published" and m["link"].endswith("/TEST/"))
            ok("six slides in order", [k[1]["image_url"].split("/")[-1] for k in kids] == IM and calls[6][1]["children"] == "1,2,3,4,5,6")
            ok("caption intact", calls[6][1]["caption"] == "½ cup 😂 #a")
            c = len(calls); await pub(d); ok("second publish does not post twice", len(calls) == c)
            for name, k in {"tall picture refused": {"images": ["tall.jpg"]}, "png refused": {"images": ["x.png"]}, "path outside media refused": {"images": ["../accounts.json"]}, "21 pictures refused": {"images": ["1.jpg"] * 21}, "long caption refused": {"caption": "x" * 2201}}.items():
                ok(name, (await draft(**k))[0])
            _, d = await draft(images=["1.jpg"]); Image.new("RGB", (1080, 1350), "white").save(W / "media" / "1.jpg")
            c = len(calls); ok("changed picture refused", (await pub(d))[0] and len(calls) == c)
            mode["user"] = "someone.else"; _, d = await draft(); ok("wrong page refused", (await pub(d))[0] and len(calls) == c); mode["user"] = "karlh.cooks"
            mode["status"] = "IN_PROGRESS"; ok("slow processing posts nothing", (await pub(d))[0] and not any("media_publish" in x[0] for x in calls[c:])); mode["status"] = "FINISHED"
            mode["publish"] = "refuse"; e, m = await pub(d); ok("clear refusal can be retried", e and "limit reached" in m and (await t("show_draft", draft_id=d["draft_id"]))[1]["status"] == "draft")
            for how in ("500", "drop"):
                _, d = await draft(); mode["publish"] = how; await pub(d); mode["publish"] = "ok"; c = len(calls)
                e, m = await pub(d); ok(f"unclear result ({how}) is not re-sent", e and "double post" in m and len(calls) == c)
asyncio.run(main()); print(f"{n[0]} passed, {n[1]} failed"); sys.exit(bool(n[1]))
