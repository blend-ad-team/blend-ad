"""번외 M 지시문 채우기. Usage: python3 render_m.py <m1|m2|m3> <workspace>
틀은 본 실험(run 07) Claude가 같은 브리프에 쓴 틀과 같게 고정한다 → 차이는 '브리프를 알고 쓴 일상극'뿐.
"""
import os, sys
here = os.path.dirname(os.path.abspath(__file__))
stage, ws = sys.argv[1], os.path.abspath(sys.argv[2])
tpl = open(os.path.join(here, {'m1': 'm1_sketch.md', 'm2': 'm2_overlay.md', 'm3': 'm3_ad.md'}[stage]), encoding='utf-8').read()
BRIEF = dict(B1='B1_cancoffee.md', B2='B2_lunchbox.md', B3='B3_splitpay.md', B4='B4_chicken.md', B5='B5_suncream.md', B6='B6_recycle.md')
FRAME = {  # run 07 Claude: B1→L, B2→D, B3→A, B4→F, B5→I, B6→K
    'B1': ('역할 치환', '탈옥 영화'), 'B2': ('형식 패러디', '자연 다큐 (동물 생태 해설)'), 'B3': ('형식 패러디', '스포츠 중계'),
    'B4': ('역할 치환', '사극 궁중물'), 'B5': ('역할 치환', '스포츠 영화의 은퇴 선수 복귀'),
    'B6': ('세계 치환', '사람의 기분을 기상청처럼 공식 예보·특보하는 세계')}
out = os.path.join(ws, 'prompts'); os.makedirs(out, exist_ok=True)
for b, f in BRIEF.items():
    t = tpl.replace('{WS}', ws).replace('{B}', b).replace('{BRIEF_FILE}', f).replace('{TYPE}', FRAME[b][0]).replace('{FRAME}', FRAME[b][1])
    assert '{' not in t, (b, t[t.index('{'):t.index('{')+20])
    if stage == 'm3': os.makedirs(os.path.join(ws, 'ad', b), exist_ok=True)
    open(os.path.join(out, f'{stage}_{b}.txt'), 'w', encoding='utf-8').write(t)
print('ok', stage, ws)
