"""4단 결과 모으기: runs/07_eval/agent/<CODE>.md + key.md → runs/07_eval/agent_pnp.md
Usage: python3 collect_pnp.py <repo_root>
"""
import os, re, sys
root = sys.argv[1]
ev = os.path.join(root, 'runs', '07_eval')
key = {}
for line in open(os.path.join(ev, 'key.md'), encoding='utf-8'):
    m = re.match(r'\| (V\d+) \| (\w+) \| (B\d) \| ([^|]+) \|', line)
    if m: key[m.group(1)] = (m.group(2), m.group(3), m.group(4).strip())
rows = []
for code, (mdl, b, cond) in key.items():
    t = open(os.path.join(ev, 'agent', code + '.md'), encoding='utf-8').read()
    v = re.search(r'판정:\s*(NP|P)', t).group(1)
    r = re.search(r'이유:\s*(.+)', t).group(1).strip()
    rows.append((mdl, b, cond, code, v, r))
rows.sort()
out = ['# 4단 에이전트 P/NP (판정자: Claude 서브에이전트, 광고안마다 1개, 장면 칸만 봄)', '',
       '| 모델 | 브리프 | 조건 | 코드 | 판정 | 이유 |', '|---|---|---|---|---|---|']
out += [f'| {a} | {b} | {c} | {d} | **{e}** | {f} |' for a, b, c, d, e, f in rows]
out += ['', '## 집계', '', '| | 틀 있음 | 틀 없음(CONTROL) | 합 |', '|---|---|---|---|']
def cnt(m=None, c=None):
    s = [r for r in rows if (m is None or r[0] == m) and (c is None or r[2].startswith(c))]
    return f"{sum(1 for r in s if r[4]=='P')}/{len(s)} P"
for m in ['claude', 'gpt']:
    out.append(f'| {m} | {cnt(m,"틀 있음")} | {cnt(m,"틀 없음")} | {cnt(m)} |')
out.append(f'| 합 | {cnt(None,"틀 있음")} | {cnt(None,"틀 없음")} | {cnt()} |')
out += ['', '## 같은 이야기 쌍 (틀 있음 → 틀 없음)', '', '| 모델 | 브리프 | 틀 있음 | 틀 없음 |', '|---|---|---|---|']
for m in ['claude', 'gpt']:
    for b in ['B1','B2','B3','B4','B5','B6']:
        s = {r[2][:4]: r[4] for r in rows if r[0]==m and r[1]==b}
        out.append(f"| {m} | {b} | {s.get('틀 있음')} | {s.get('틀 없음')} |")
open(os.path.join(ev, 'agent_pnp.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
