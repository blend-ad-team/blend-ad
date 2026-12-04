"""5단 준비: 사람 평가 폴더. 띱 레코드는 섞지 않는다(2026-12-04 결정, 07_decisions.md).
Usage: python3 make_human.py <repo_root>
입력: runs/07_eval/key.md, runs/07_eval/scenes/V###.md (4단과 같은 장면 텍스트)
출력: runs/07_eval/human/평가자1.md, 평가자2.md (평가지), answers/<평가자>.md (답 칸), key.md (대응표)
배정: 12쌍(모델×브리프)마다 두 평가자가 서로 다른 버전을 본다.
      모델마다 평가자1은 틀 있음 3편 + 틀 없음 3편, 평가자2는 그 반대.
"""
import os, re, sys, random
root = sys.argv[1]
ev = os.path.join(root, 'runs', '07_eval')
out = os.path.join(ev, 'human'); os.makedirs(os.path.join(out, 'answers'), exist_ok=True)
key = {}
for line in open(os.path.join(ev, 'key.md'), encoding='utf-8'):
    m = re.match(r'\| (V\d+) \| (\w+) \| (B\d) \| ([^|]+) \|', line)
    if m: key[(m.group(2), m.group(3), m.group(4).strip()[:4])] = m.group(1)
rng = random.Random(20261204)  # 고정 시드
BS = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6']
sheets = {'평가자1': [], '평가자2': []}
for mdl in ['claude', 'gpt']:
    framed_for_1 = set(rng.sample(BS, 3))
    for b in BS:
        c1 = '틀 있음' if b in framed_for_1 else '틀 없음'
        c2 = '틀 없음' if c1 == '틀 있음' else '틀 있음'
        sheets['평가자1'].append((mdl, b, c1, key[(mdl, b, c1)]))
        sheets['평가자2'].append((mdl, b, c2, key[(mdl, b, c2)]))
v_nums = {int(v[1:]) for v in key.values()}
codes = random.Random(20261205).sample(sorted(set(range(100, 1000)) - v_nums), 24)  # 4단 V 코드와 숫자 안 겹치게
hcode = {}
ci = 0
for ev_name in sheets:
    for it in sheets[ev_name]:
        hcode[it[3]] = f'H{codes[ci]}'; ci += 1
QUESTION = ('이 장면대로 만든 영상을 유튜브에서 봤다고 할 때, (1) 무슨 이야기인지 따라갈 수 있고, '
            '(2) 무엇을 광고하는지 알겠고, (3) 억지스럽거나 "이 사람 왜 이래?" 싶은 데가 없으면 **P**. '
            '셋 중 하나라도 아니면 **NP**.')
krows = []
for name, items in sheets.items():
    rng.shuffle(items)
    parts = [f'# 평가지 ({name})', '',
             '아래는 유튜브 스케치 영상 12편의 장면 요약입니다. 의도나 배경은 알려드리지 않습니다.',
             '한 편씩 읽고, 편마다 하나만 답해 주세요.', '', f'**P / NP**: {QUESTION}', '',
             '답은 `answers/' + name + '.md`의 칸에 적어 주세요. NP면 (1)(2)(3) 중 어디서 걸렸는지와 장면 번호를 한 줄로.',
             '앞 편으로 돌아가 답을 고치지 말아 주세요.', '']
    ans = [f'# 답 ({name})', '', '형식: `코드: P 또는 NP — 이유 한 줄`', '']
    for i, (mdl, b, cond, v) in enumerate(items, 1):
        t = open(os.path.join(ev, 'scenes', v + '.md'), encoding='utf-8').read()
        body = re.sub(r'^# 장면 요약 V\d+\s*', '', t).strip()
        h = hcode[v]
        parts += ['---', '', f'## {i}. {h}', '', body, '']
        ans.append(f'{h}: ')
        krows.append((h, name, str(i), mdl, b, cond, v))
    open(os.path.join(out, name + '.md'), 'w', encoding='utf-8').write('\n'.join(parts) + '\n')
    p = os.path.join(out, 'answers', name + '.md')
    if not os.path.exists(p):  # 이미 적힌 답은 덮어쓰지 않음
        open(p, 'w', encoding='utf-8').write('\n'.join(ans) + '\n')
with open(os.path.join(out, 'key.md'), 'w', encoding='utf-8') as f:
    f.write('# 사람 평가 대응표 (평가자에게 보여 주지 않음)\n\n| 코드 | 평가자 | 순서 | 모델 | 브리프 | 조건 | 4단 코드 |\n|---|---|---|---|---|---|---|\n')
    for r in krows: f.write('| ' + ' | '.join(r) + ' |\n')
for r in krows: print(*r)
