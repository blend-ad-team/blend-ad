"""6단 일치도: 4단 에이전트 판정 vs 5단 사람 판정 → runs/07_eval/agreement.md
Usage: python3 agreement.py <repo_root>
광고안마다 사람 1명(엇갈린 배정)이라 다수결 없이 그 사람 판정을 쓴다.
"""
import os, re, sys
root = sys.argv[1]
ev = os.path.join(root, 'runs', '07_eval')
hk = {}  # H코드 → (평가자, 모델, 브리프, 조건, V코드)
for l in open(os.path.join(ev, 'human', 'key.md'), encoding='utf-8'):
    m = re.match(r'\| (H\d+) \| (평가자\d) \| \d+ \| (\w+) \| (B\d) \| (틀 \S+) \| (V\d+) \|', l)
    if m: hk[m.group(1)] = m.groups()[1:]
hum = {}
for n in ['평가자1', '평가자2']:
    for l in open(os.path.join(ev, 'human', 'answers', n + '.md'), encoding='utf-8'):
        m = re.match(r'(H\d+): (NP|P)\b(?: — (.*))?', l)
        if m: hum[m.group(1)] = (m.group(2), (m.group(3) or '').strip())
ag = {}
for v in {x[4] for x in hk.values()}:
    t = open(os.path.join(ev, 'agent', v + '.md'), encoding='utf-8').read()
    ag[v] = (re.search(r'판정:\s*(NP|P)', t).group(1), re.search(r'이유:\s*(.+)', t).group(1).strip())
rows = sorted((m, b, c, h, e, v) for h, (e, m, b, c, v) in hk.items())
assert len(rows) == 24 and len(hum) == 24
def short(s, n=160): return s if len(s) <= n else s[:n] + '…'
out = ['# 6단 일치도 (run 07)', '',
       '- 에이전트: 4단 판정(Claude 서브에이전트, 광고안마다 1개). 사람: 5단(이 실험을 모르는 2명, 엇갈린 배정이라 광고안마다 1명).',
       '- 같은 질문(prompts/judge_pnp.md), 같은 장면 글. 일치 = 두 판정이 같음.', '',
       '| 모델 | 브리프 | 조건 | 에이전트 | 사람 | 평가자 | 일치 |', '|---|---|---|---|---|---|---|']
match = []
for m, b, c, h, e, v in rows:
    a, hu = ag[v][0], hum[h][0]
    ok = a == hu; match.append((m, c, a, hu, ok))
    out.append(f'| {m} | {b} | {c} | {a} | {hu} | {e} | {"O" if ok else "**X**"} |')
def rate(f):
    s = [x for x in match if f(x)]
    return f'{sum(x[4] for x in s)}/{len(s)}'
out += ['', '## 일치율', '', '| 묶음 | 일치 |', '|---|---|',
        f'| 전체 | {rate(lambda x: True)} |',
        f'| Claude | {rate(lambda x: x[0]=="claude")} |', f'| GPT | {rate(lambda x: x[0]=="gpt")} |',
        f'| 틀 있음 | {rate(lambda x: x[1]=="틀 있음")} |', f'| 틀 없음 | {rate(lambda x: x[1]=="틀 없음")} |']
for n in ['평가자1', '평가자2']:
    s = [(ag[v][0] == hum[h][0]) for m, b, c, h, e, v in rows if e == n]
    out.append(f'| {n} 담당 12편 | {sum(s)}/{len(s)} |')
ap, hp = sum(x[2] == 'P' for x in match), sum(x[3] == 'P' for x in match)
both = {(a, hu): sum(1 for x in match if x[2] == a and x[3] == hu) for a in 'P NP'.split() for hu in 'P NP'.split()}
out += ['', '## 2×2 (행: 에이전트, 열: 사람)', '', '| | 사람 P | 사람 NP |', '|---|---|---|',
        f'| 에이전트 P | {both[("P","P")]} | {both[("P","NP")]} |', f'| 에이전트 NP | {both[("NP","P")]} | {both[("NP","NP")]} |', '',
        f'P 수: 에이전트 {ap}/24, 사람 {hp}/24.', '',
        '## 판정이 다른 광고안 — 양쪽 이유', '',
        '| 모델 | 브리프 | 조건 | 에이전트 | 에이전트 이유 | 사람 | 사람 이유 (길면 앞부분, 전문은 answers/) |', '|---|---|---|---|---|---|---|']
for m, b, c, h, e, v in rows:
    if ag[v][0] != hum[h][0]:
        hr = hum[h][1].replace('|', '/') or '(이유 없음)'
        out.append(f'| {m} | {b} | {c} | {ag[v][0]} | {ag[v][1].replace("|","/")} | {hum[h][0]} ({e}) | {short(hr)} |')
open(os.path.join(ev, 'agreement.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
