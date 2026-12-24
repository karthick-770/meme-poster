"""Pictures with ChatGPT: Codex signed in with the owner's ChatGPT plan (no API key). See DAILY.md for the sign-in.
from gpt_pictures import make; make(prompt, out, refs=[...])"""
import glob, os, shutil, subprocess, tempfile
HOME = os.environ.get('CODEX_HOME', '/root/.gpt-mcp/cooking')

def make(prompt, out, refs=(), timeout=560):
    env = dict(os.environ, CODEX_HOME=HOME)
    if os.path.exists('/root/.ccr/ca-bundle.crt'): env.setdefault('SSL_CERT_FILE', '/root/.ccr/ca-bundle.crt')
    ask = ('Use the image generation tool exactly once to make one image from this brief. '
           'Do not run commands, do not write files, do not make variations. Reply only DONE, or the error text.\n\n' + prompt)
    with tempfile.TemporaryDirectory() as wd:
        cmd = ['codex', 'exec', '--json', '--sandbox', 'read-only', '--skip-git-repo-check', '-C', wd]
        for r in refs: cmd += ['-i', os.path.abspath(r)]
        try: p = subprocess.run(cmd + ['--', ask], env=env, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired: return 'timed out'
    tid = next((l.split('"thread_id":"')[1].split('"')[0] for l in p.stdout.splitlines() if '"thread_id":"' in l), None)
    got = sorted(glob.glob(f'{HOME}/generated_images/{tid}/*')) if tid else []
    if not got: return 'no picture: ' + (p.stdout[-600:] + p.stderr[-300:]).replace('\n', ' ')
    shutil.copy(got[-1], out)
    return 'ok'
