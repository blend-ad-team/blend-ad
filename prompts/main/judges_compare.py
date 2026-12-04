"""판정자 비교: Claude(agent/) · GPT(agent_gpt/) · Gemini(agent_gemini/) 판정을 사람 판정과 나란히 → runs/07_eval/judges.md
Usage: python3 judges_compare.py <repo_root>   (있는 판정자 폴더만 쓴다)
"""
import os, re, sys
root = sys.argv[1]
ev = os.path.join(root, 'runs', '07_eval')
J = [(n, d) for n, d in [('Claude', 'agent'), ('GPT', 'agent_gpt'), ('Gemini', 'agent_gemini')]
     if os.path.isdir(os.path.join(ev, d)) and len(os.listdir(os.path.join(ev, d))) == 24]
hk = {}
for l in open(os.path.join(ev, 'human', 'key.md'), encoding='utf-8'):
    m = re.match(r'\| (H\d+) \| (평가자\d) \| \d+ \| (\w+) \| (B\d) \| (틀 \S+) \| (V\d+) \|', l)
    if m: hk[m.group(6)] = (m.group(3), m.group(4), m.group(5), m.group(1))
hum = {}
for n in ['평가자1', '평가자2']:
    for l in open(os.path.join(ev, 'human', 'answers', n + '.md'), encoding='utf-8'):
        m = re.match(r'(H\d+): (NP|P)\b', l)
        if m: hum[m.group(1)] = m.group(2)
V = {}
for name, d in J:
    for v in hk:
        t = open(os.path.join(ev, d, v + '.md'), encoding='utf-8').read()
        V[(name, v)] = (re.search(r'판정:\s*(NP|P)', t).group(1), re.search(r'이유:\s*(.+)', t).group(1).strip())
rows = sorted(hk.items(), key=lambda kv: kv[1][:3])
names = [n for n, _ in J]
def P(f, who):
    s = [v for v, k in rows if f(k)]
    return sum((hum[hk[v][3]] if who == '사람' else V[(who, v)][0]) == 'P' for v in s), len(s)
def fmt(a): return f'{a[0]}/{a[1]}'
out = ['# 판정자 비교 (run 07, 광고안 24편)', '',
       '- 모든 판정자가 같은 질문(prompts/judge_pnp.md)과 같은 장면 파일(scenes/V###.md)만 받음. 광고안마다 따로 실행.',
       '- Claude: 서브에이전트(4단). GPT: codex exec gpt-6-astra, 읽기 전용, 광고안마다 떨어진 폴더. Gemini: 아래 기록 참고.', '',
       '## 광고안별', '', '| 모델 | 브리프 | 조건 | 코드 | ' + ' | '.join(names) + ' | 사람 |', '|---|---|---|---|' + '---|' * (len(names) + 1)]
for v, (m, b, c, h) in rows:
    out.append(f'| {m} | {b} | {c} | {v} | ' + ' | '.join(V[(n, v)][0] for n in names) + f' | {hum[h]} |')
out += ['', '## P 수 (행: 만든 모델·조건, 열: 판정자)', '', '| | ' + ' | '.join(names) + ' | 사람 |', '|---|' + '---|' * (len(names) + 1)]
for lab, f in [('Claude가 만든 것', lambda k: k[0] == 'claude'), ('GPT가 만든 것', lambda k: k[0] == 'gpt'),
               ('틀 있음', lambda k: k[2] == '틀 있음'), ('틀 없음', lambda k: k[2] == '틀 없음'), ('전체', lambda k: True)]:
    out.append(f'| {lab} | ' + ' | '.join(fmt(P(f, n)) for n in names + ['사람']) + ' |')
out += ['', '## 사람과의 일치', '', '| 판정자 | 일치 | 사람 P·판정자 NP | 사람 NP·판정자 P |', '|---|---|---|---|']
for n in names:
    a = [(V[(n, v)][0], hum[k[3]]) for v, k in rows]
    out.append(f'| {n} | {sum(x == y for x, y in a)}/24 | {sum(x == "NP" and y == "P" for x, y in a)} | {sum(x == "P" and y == "NP" for x, y in a)} |')
if len(names) > 1:
    out += ['', '## 판정자끼리 일치', '', '| | 일치 |', '|---|---|']
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            out.append(f'| {names[i]}–{names[j]} | {sum(V[(names[i], v)][0] == V[(names[j], v)][0] for v in hk)}/24 |')
out += ['', '## 이유 (판정자별 전문)', '']
for v, (m, b, c, h) in rows:
    out.append(f'**{m} {b} {c} ({v})** — 사람 {hum[h]}')
    for n in names: out.append(f'- {n} {V[(n, v)][0]}: {V[(n, v)][1]}')
    out.append('')
open(os.path.join(ev, 'judges.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out[:out.index('## 이유 (판정자별 전문)')]))
