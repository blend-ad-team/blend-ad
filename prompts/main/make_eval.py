"""4단 준비: 광고안 24편의 '장면 단위 기술'만 잘라 무작위 코드 이름으로 저장한다.
Usage: python3 make_eval.py <repo_root>
출력: runs/07_eval/scenes/<CODE>.md, runs/07_eval/key.md (코드 → 모델/브리프/조건)
"""
import os, re, sys, random
root = sys.argv[1]
out = os.path.join(root, 'runs', '07_eval'); os.makedirs(os.path.join(out, 'scenes'), exist_ok=True)
items = []
for mdl in ['claude', 'gpt']:
    for b in ['B1', 'B2', 'B3', 'B4', 'B5', 'B6']:
        for cond, fn in [('틀 있음', 'AD_S2.md'), ('틀 없음(CONTROL)', 'AD_S1.md')]:
            items.append((mdl, b, cond, os.path.join(root, 'runs', f'07_{mdl}', 'ad', b, fn)))
rng = random.Random(20261204)  # 고정 시드: 다시 돌려도 같은 코드
codes = rng.sample(range(100, 1000), len(items))
rows = []
for (mdl, b, cond, path), c in zip(items, codes):
    t = open(path, encoding='utf-8').read()
    m = re.search(r'^## 장면 단위 기술[^\n]*\n(.*?)(?=^## )', t, re.S | re.M)
    sc = m.group(1).strip()
    code = f'V{c}'
    open(os.path.join(out, 'scenes', code + '.md'), 'w', encoding='utf-8').write(f'# 장면 요약 {code}\n\n{sc}\n')
    rows.append((code, mdl, b, cond, os.path.relpath(path, root)))
rows.sort()
with open(os.path.join(out, 'key.md'), 'w', encoding='utf-8') as f:
    f.write('# 코드 대응표 (판정자·평가자에게 보여 주지 않음)\n\n| 코드 | 모델 | 브리프 | 조건 | 원본 |\n|---|---|---|---|---|\n')
    for r in rows: f.write('| ' + ' | '.join(r) + ' |\n')
print(len(rows), 'scenes written')
for r in rows: print(r[0], r[1], r[2], r[3])
