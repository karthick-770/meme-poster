"""Pictures on this machine with FLUX.2 klein 4B (open model, Apache 2.0): free, no daily limit, nothing leaves the machine.
Needs /opt/flux/v (python venv: torch diffusers transformers accelerate safetensors pillow) and /opt/flux/m (the files of black-forest-labs/FLUX.2-klein-4B from Hugging Face, 16 GB).
/opt/flux/v/bin/python auto/local_pictures.py jobs.json     jobs: [{"out": "a.jpg", "prompt": "...", "refs": ["char.jpg"], "seed": 1, "w": 896, "h": 1120, "steps": 4}]
Finished pictures are skipped, so it can be stopped and started again."""
import gc, json, os, sys, time, torch
from PIL import Image
from diffusers import Flux2KleinPipeline
M = os.environ.get('FLUX', '/opt/flux/m'); torch.set_num_threads(os.cpu_count()); T = torch.bfloat16
cpu = open('/proc/cpuinfo').read()
if 'amx_bf16' not in cpu and 'avx512_bf16' not in cpu:  # slower machines: the model stays small in memory (bfloat16), but every layer is calculated in float32, many times faster there
    torch.nn.Linear.forward = lambda m, x: torch.nn.functional.linear(x.float(), m.weight.float(), None if m.bias is None else m.bias.float()).to(x.dtype)
    f32 = lambda x: x.float() if x is not None and x.is_floating_point() else x
    torch.nn.Conv2d._conv_forward = lambda m, x, w, b: torch.nn.functional.conv2d(x.float(), w.float(), f32(b), m.stride, m.padding, m.dilation, m.groups).to(x.dtype)
    sdpa = torch.nn.functional.scaled_dot_product_attention
    torch.nn.functional.scaled_dot_product_attention = lambda query, key, value, attn_mask=None, **a: sdpa(query.float(), key.float(), value.float(), attn_mask=f32(attn_mask), **a).to(query.dtype)
    print('slow machine type: about 3 times longer per picture', flush=True)
J = [j for j in json.load(open(sys.argv[1])) if not os.path.exists(j['out'])]
if not J: sys.exit('nothing to do')
t = time.time(); p = Flux2KleinPipeline.from_pretrained(M, transformer=None, vae=None, torch_dtype=T); E = {}
with torch.no_grad():
    for j in J:
        if j['prompt'] not in E: E[j['prompt']] = p.encode_prompt(j['prompt'], device='cpu')[0]
print('words read', round(time.time() - t), 's', flush=True); del p; gc.collect()
p = Flux2KleinPipeline.from_pretrained(M, text_encoder=None, tokenizer=None, torch_dtype=T); p.set_progress_bar_config(disable=True)
def small(f, n=768): i = Image.open(f).convert('RGB'); i.thumbnail((n, n)); return i
for j in J:
    t = time.time(); r = [small(f, j.get('ref_size', 768)) for f in j.get('refs', [])]
    with torch.no_grad():
        i = p(prompt_embeds=E[j['prompt']], image=r or None, width=j.get('w', 896), height=j.get('h', 1120), num_inference_steps=j.get('steps', 4), guidance_scale=1.0, generator=torch.Generator('cpu').manual_seed(j.get('seed', 1))).images[0]
    i.save(j['out'], quality=95); print(j['out'], round(time.time() - t), 's', flush=True)
