"""라이브 데모 작업 폴더 만들기: demo/live/ws/ 에 3단 스킬 + run 07 Claude 라이브러리(1·2단 결과, 브리프 전에 미리 만든 것) + 목차.
Usage: python3 demo/live/setup_ws.py <repo_root>
목차(INDEX.md)는 극 고르기 에이전트가 24편을 다 읽지 않고 후보를 좁히게 하려는 것. 각 극의 제목·소재·결말 한 줄·틀을 원문에서 그대로 옮긴다.
"""
import os, re, sys, shutil, json
root = sys.argv[1]
ws = os.path.join(root, 'demo', 'live', 'ws')
lib_src = os.path.join(root, 'runs', '07_claude', 'library')
if os.path.isdir(ws): shutil.rmtree(ws)
os.makedirs(os.path.join(ws, 'skills'), exist_ok=True)
shutil.copytree(os.path.join(root, 'skills', 'stage3_ad'), os.path.join(ws, 'skills', 'stage3_ad'))
shutil.copytree(lib_src, os.path.join(ws, 'library'))
os.makedirs(os.path.join(ws, 'briefs'), exist_ok=True)
shutil.copy(os.path.join(root, 'prompts', 'judge_pnp.md'), os.path.join(ws, 'judge_pnp.md'))

def sec(t, pat):
    m = re.search(r'^## ' + pat + r'[^\n]*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''
# 극별 틀 이름: runs/07_decisions.md 2단 결과 줄("고른 틀 — Claude: ...")에서 읽는다
dec = open(os.path.join(root, 'runs', '07_decisions.md'), encoding='utf-8').read()
FRAME = dict(re.findall(r'([A-L]) ([^/.]+?)(?= /|\.$)', re.search(r'고른 틀 — Claude: ([^\n]*?\.)', dec).group(1)))
rows, lib = ['# 라이브러리 목차 (원문: S1_X.md 일상극, S2_X.md 틀 씌운 판)', ''], []
for x in 'ABCDEFGHIJKL':
    s1 = open(os.path.join(lib_src, f'S1_{x}.md'), encoding='utf-8').read()
    s2 = open(os.path.join(lib_src, f'S2_{x}.md'), encoding='utf-8').read()
    t1, t2 = s1.splitlines()[0].lstrip('# ').strip(), s2.splitlines()[0].lstrip('# ').strip()
    frame = sec(s2, '(?:덮어씌운 )?틀')
    end = sec(s1, '결말 한 줄')
    rows += [f'## {x}', f'- S1 「{t1}」 소재: {sec(s1, "소재")}', f'- 결말 한 줄: {end}', f'- S2 「{t2}」 틀: {FRAME[x].strip()} — {frame}', '']
    lib.append({'x': x, 's1': t1, 's2': t2, 'end': end.split('(그 이유')[0].strip(), 'frame': FRAME[x].strip()})
open(os.path.join(ws, 'library', 'INDEX.md'), 'w', encoding='utf-8').write('\n'.join(rows))
json.dump(lib, open(os.path.join(root, 'demo', 'live', 'library.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('ws ready:', ws, '| library', len(lib))
