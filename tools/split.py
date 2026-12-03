#!/usr/bin/env python3
"""Split the single-file app into index.html + cached assets, with no behavior change.
usage: split.py <srcDir> <outDir>"""
import sys, os, re, json, base64, hashlib, io
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out + '/assets', exist_ok=True)
s = open(src + '/index.html', encoding='utf8').read()
h8 = lambda b: hashlib.sha1(b if isinstance(b, bytes) else b.encode()).hexdigest()[:8]
def put(name, data):
    b = data if isinstance(data, bytes) else data.encode('utf8')
    open(f'{out}/assets/{name}', 'wb').write(b); return f'assets/{name}?v={h8(b)}'
def once(old, new):
    global s
    assert s.count(old) == 1, ('not unique', old[:80], s.count(old)); s = s.replace(old, new)

# 1) top-level <style> (fonts + base styles) -> assets/base.css, linked at the same spot (cascade order kept)
m = re.search(r'<style>\n(@font-face.*?)</style>', s, re.S)
once(m.group(0), f'<link rel="stylesheet" href="{put("base.css", m.group(1))}">')

# 2) Firebase bundle -> assets/firebase.js (synchronous, same position)
m = re.search(r'<script>(\(\(\)=>\{var Pg=\(\)=>\{\};.*?)</script>', s, re.S)
assert 'window.FB=' in m.group(1)
once(m.group(0), f'<script src="{put("firebase.js", m.group(1))}"></script>')

# 3) seed data constants -> assets/seed.js, loaded right before the main script
dec = json.JSONDecoder(); seeds = []
for name in ['EXEC_SEED', 'STRAT_SEED', 'OFF_SEED']:
    mm = re.search(r'^const ' + name + r'\s*=\s*', s, re.M); a = mm.end()
    obj, n = dec.raw_decode(s[a:]); end = a + n
    assert s[end] == ';'; stmt = s[mm.start():end + 1]
    seeds.append(stmt); once(stmt, f'/* {name}: assets/seed.js */')
seed_src = '\n'.join(seeds) + '\n'
main_open = '<script>\n/* EXEC_SEED: assets/seed.js */'
once(main_open, f'<script src="{put("seed.js", seed_src)}"></script>\n' + main_open)

# 4) logos -> image files; loaded back into the same variables as data URLs at startup
def logo(var, fname):
    mm = re.search(r"const " + var + r"='data:(image/[a-z]+);base64,([A-Za-z0-9+/=]+)';", s)
    raw = base64.b64decode(mm.group(2))
    if fname.endswith('.png'):  # lossless re-encode only if pixels are identical
        im = Image.open(io.BytesIO(raw)); buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
        im2 = Image.open(io.BytesIO(buf.getvalue()))
        if im.mode == im2.mode and im.tobytes() == im2.tobytes() and len(buf.getvalue()) < len(raw): raw = buf.getvalue()
    url = put(fname, raw)
    once(mm.group(0), f"let {var}=new URL('{url}',location.href).href;")
    return var
logo('WZ_LOGO', 'wz-logo.jpg'); logo('DAWAH_LOGO', 'dawah-logo.png')
loader = ("/* الشعاران في ملفين مستقلين: يُحمَّلان مرة واحدة ويُحوَّلان إلى نفس الصيغة المدمجة السابقة */\n"
  "(function(){const L=(u,f)=>fetch(u).then(r=>{if(!r.ok)throw 0;return r.blob()}).then(b=>new Promise(res=>{const fr=new FileReader();fr.onload=()=>res(fr.result);fr.readAsDataURL(b)})).then(f).catch(()=>{});\n"
  " L(WZ_LOGO,d=>WZ_LOGO=d); L(DAWAH_LOGO,d=>DAWAH_LOGO=d)})();\n")
mm = re.search(r"let DAWAH_LOGO=[^\n]*\n", s); s = s[:mm.end()] + loader + s[mm.end():]

# 5) ministry vector symbol (only used for Word export / event doc) -> assets/wzara.svg, injected at startup
mm = re.search(r'<symbol id="i-wzara".*?</symbol>\n', s, re.S)
sym = mm.group(0); once(sym, '')
svg_url = put('wzara-symbol.svg', sym)
inj = ("/* رمز شعار الوزارة المتجه (لملفات الوورد) في ملف مستقل يُضاف إلى الصفحة عند الفتح */\n"
  f"fetch('{svg_url}').then(r=>r.ok?r.text():'').then(t=>{{if(!t||document.getElementById('i-wzara'))return; const g=document.getElementById('i-logo'); if(g)g.parentNode.insertAdjacentHTML('afterbegin',t)}}).catch(()=>{{}});\n")
s = s[:mm.start()] + s[mm.start():]  # no-op, keep position
mm = re.search(r"let WZ_LOGO=[^\n]*\n", s); s = s[:mm.start()] + inj + s[mm.start():]

open(out + '/index.html', 'w', encoding='utf8').write(s)
print('index.html', len(s.encode()), 'bytes')
for f in sorted(os.listdir(out + '/assets')): print(' assets/' + f, os.path.getsize(f'{out}/assets/{f}'))
