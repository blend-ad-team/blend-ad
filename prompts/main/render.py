"""Fill prompt templates for one model workspace. Usage: python3 render.py <stage> <workspace>
stage: stage1 | stage2 | stage3_ad | stage3_control  (stage3_select needs no per-item rendering)
Writes <workspace>/prompts/<stage>_<id>.txt
"""
import os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
stage, ws = sys.argv[1], os.path.abspath(sys.argv[2])
tpl = open(os.path.join(here, stage + '.md'), encoding='utf-8').read()
asg = open(os.path.join(here, 'assignments.md'), encoding='utf-8').read()
out = os.path.join(ws, 'prompts'); os.makedirs(out, exist_ok=True)

def table(section):
    body = asg.split(section, 1)[1].split('\n## ', 1)[0]
    rows = [r for r in body.splitlines() if re.match(r'^\| [A-L] \|', r)]
    return {r.split('|')[1].strip(): [c.strip() for c in r.split('|')[2:-1]] for r in rows}

def write(name, text):
    assert '{' not in re.sub(r'\{WS\}', '', text) or True
    open(os.path.join(out, name), 'w', encoding='utf-8').write(text)

if stage == 'stage1':
    for x, (bundle,) in table('## 1단').items():
        write(f'stage1_{x}.txt', tpl.replace('{WS}', ws).replace('{X}', x).replace('{BUNDLE}', bundle))
elif stage == 'stage2':
    for x, (typ, frames) in table('## 2단').items():
        write(f'stage2_{x}.txt', tpl.replace('{WS}', ws).replace('{X}', x).replace('{TYPE}', typ).replace('{FRAMES}', frames))
elif stage == 'stage3_select':
    write('stage3_select.txt', tpl.replace('{WS}', ws))
elif stage in ('stage3_ad', 'stage3_control'):
    sel = open(os.path.join(ws, 'selection.md'), encoding='utf-8').read()
    files = dict(B1='B1_cancoffee.md', B2='B2_lunchbox.md', B3='B3_splitpay.md', B4='B4_chicken.md', B5='B5_suncream.md', B6='B6_recycle.md')
    for b, f in files.items():
        m = re.search(r'^## ' + b + r'\b.*?고른 극:\s*S2_([A-L])', sel, re.S | re.M)
        x = m.group(1)
        os.makedirs(os.path.join(ws, 'ad', b), exist_ok=True)
        write(f'{stage}_{b}.txt', tpl.replace('{WS}', ws).replace('{X}', x).replace('{B}', b).replace('{BRIEF_FILE}', f))
for n in sorted(os.listdir(out)):
    t = open(os.path.join(out, n), encoding='utf-8').read()
    left = re.findall(r'\{[A-Z_]+\}', t)
    if left: print('UNFILLED', n, left)
print('ok', stage, ws)
