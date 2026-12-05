"""번외 M 평가 준비: 광고안 6편의 장면 칸 → 무작위 코드(E###), 평가자 두 명 모두 6편 전부(순서는 따로 섞음).
Usage: python3 make_eval_m.py <repo_root>
출력: runs/extra_m_claude/eval/scenes/E###.md, human/평가자N.md (07과 같은 평가지 꼴), human/key.md, human/answers/
"""
import os, re, sys, random
root = sys.argv[1]
base = os.path.join(root, 'runs', 'extra_m_claude')
ev = os.path.join(base, 'eval'); hd = os.path.join(ev, 'human')
for d in ['scenes', 'human/answers']: os.makedirs(os.path.join(ev, d), exist_ok=True)
used = set()  # 07의 V·H 코드 숫자와 안 겹치게
for f in ['runs/07_eval/key.md', 'runs/07_eval/human/key.md']:
    used |= {int(x) for x in re.findall(r'\| [VH](\d+) \|', open(os.path.join(root, f), encoding='utf-8').read())}
rng = random.Random(20261206)
BS = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6']
codes = dict(zip(BS, (f'E{n}' for n in rng.sample(sorted(set(range(100, 1000)) - used), 6))))
body = {}
for b in BS:
    t = open(os.path.join(base, 'ad', b, 'AD_S2.md'), encoding='utf-8').read()
    sc = re.search(r'^## 장면 단위 기술[^\n]*\n(.*?)(?=^## )', t, re.S | re.M).group(1).strip()
    body[b] = sc
    open(os.path.join(ev, 'scenes', codes[b] + '.md'), 'w', encoding='utf-8').write(f'# 장면 요약 {codes[b]}\n\n{sc}\n')
q = re.search(r'\*\*P / NP\*\*: (.+)', open(os.path.join(root, 'prompts', 'judge_pnp.md'), encoding='utf-8').read()).group(1).strip()
rows = []
for name in ['평가자1', '평가자2']:
    order = BS[:]; rng.shuffle(order)
    parts = [f'# 평가지 2차 ({name})', '', f'**P / NP**: {q}', '']
    for i, b in enumerate(order, 1):
        parts += ['---', '', f'## {i}. {codes[b]}', '', body[b], '']
        rows.append((codes[b], name, str(i), 'claude', b, '번외 M (틀 있음)', f'runs/extra_m_claude/ad/{b}/AD_S2.md'))
    open(os.path.join(hd, name + '.md'), 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
with open(os.path.join(hd, 'key.md'), 'w', encoding='utf-8') as f:
    f.write('# 번외 M 사람 평가 대응표 (평가자에게 보여 주지 않음)\n\n| 코드 | 평가자 | 순서 | 모델 | 브리프 | 조건 | 원본 |\n|---|---|---|---|---|---|---|\n')
    for r in rows: f.write('| ' + ' | '.join(r) + ' |\n')
for r in rows: print(*r[:5])
