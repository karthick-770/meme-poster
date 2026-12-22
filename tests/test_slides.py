"""Runs make_slides.py against a fake OpenAI. Costs nothing."""
import base64, io, json, os, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent.parent
W = Path(tempfile.mkdtemp()); calls, mode = [], {"code": 200}
class F(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        b = self.rfile.read(int(self.headers["Content-Length"])); calls.append((self.path, b))
        o = io.BytesIO(); Image.new("RGB", (1088, 1360), "gold").save(o, "PNG")
        r = {"data": [{"b64_json": base64.b64encode(o.getvalue()).decode()}], "usage": {"output_tokens": 10}} if mode["code"] == 200 else {"error": {"message": "bad key sk-abc123"}}
        self.send_response(mode["code"]); self.end_headers(); self.wfile.write(json.dumps(r).encode())
s = ThreadingHTTPServer(("127.0.0.1", 0), F); threading.Thread(target=s.serve_forever, daemon=True).start()
def run(*a, limit="14"):
    env = {**os.environ, "MEME_POSTER_HOME": str(W), "OPENAI_TEST_BASE": f"http://127.0.0.1:{s.server_port}", "IMAGE_DAILY_LIMIT": limit, "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"}
    r = subprocess.run([sys.executable, str(HERE / "make_slides.py"), str(HERE / "cases/case-02-lemon-rice.json"), *a], env=env, capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
n = [0, 0]
def ok(name, c): n[not c] += 1; print("PASS" if c else "FAIL", name)
N = len(json.load(open(HERE / "cases/case-02-lemon-rice.json"))["slides"])
D = W / "media/case-02-lemon-rice"
mode["code"] = 401; c, o = run(); ok("bad key stops after one try, key hidden", c and len(calls) == 1 and "sk-abc" not in o)
mode["code"] = 200; calls.clear(); c, o = run()
ok("every slide made", c == 0 and len(list(D.glob("*.jpg"))) == N)
ok("slide 1 first, then styled on it", [x[0].split("/")[-1] for x in calls] == ["generations"] + ["edits"] * (N - 1) and all(b'name="image"' in x[1] for x in calls[1:]))
ok("size is 1080x1350", all(Image.open(p).size == (1080, 1350) for p in D.glob("*.jpg")))
calls.clear(); run(); ok("second run costs nothing", not calls)
run("--only", "3", "--redo"); ok("one slide can be redone", len(calls) == 1)
calls.clear(); c, o = run("--redo", limit=str(N + 3)); ok("daily limit holds", c and len(calls) == 1 and "Daily limit" in o)
print(f"{n[0]} passed, {n[1]} failed"); sys.exit(bool(n[1]))
