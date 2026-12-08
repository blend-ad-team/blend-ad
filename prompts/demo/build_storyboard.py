"""발표용 콘티 데모: 「정산 더비」가 브리프에서 광고 콘티가 되기까지를 클릭으로 넘겨 보여 준다.
Usage: python3 prompts/demo/build_storyboard.py   → demo/storyboard/index.html (서버 없이 더블클릭으로 열림)

- 브리프, 일상극, 컨셉, 극 고르기, 광고안 원문, 판정 이유는 run 07 파일에서 그대로 읽는다.
- 콘티 6칸(그림 + 자막)은 실제 광고안(8장면, 0:1 자책골로 끝남)을 발표용으로 줄여 각색한 것이다. 화면에 그렇게 표시한다.
- 그림: s2~s4는 광고안 4장을 제미나이로 그린 것, s1·s5는 각색한 콘티용으로 제미나이로 그린 것. 실험·평가에는 쓰지 않았다.
"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()

def sec(t, head):
    m = re.search(r'^## ' + head + r'[^\n]*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return m.group(1).strip()

brief = R('runs/06_main/briefs/B3_splitpay.md')  # run 07도 같은 브리프 파일을 썼다(07 프롬프트의 B3_splitpay.md)
s1, s2, ad, selection = R('runs/07_claude/library/S1_A.md'), R('runs/07_claude/library/S2_A.md'), R('runs/07_claude/ad/B3/AD_S2.md'), R('runs/07_claude/selection.md')
judges, human2 = R('runs/07_eval/judges.md'), R('runs/07_eval/human/answers/평가자2.md')

def scene(t, n):
    m = re.search(r'^\s*%d\. (.*?)(?=^\s*%d\. |^## |\Z)' % (n, n + 1), t, re.S | re.M)
    return re.sub(r'\s+', ' ', m.group(1)).strip()

b3 = sec(selection, 'B3 정산 앱')
D = {
  'brief': [l[2:] for l in brief.splitlines() if l.startswith('- ')],
  's1_title': s1.splitlines()[0].lstrip('# '),
  's1_end': re.sub(r'\s+', ' ', sec(s1, '결말 한 줄')),
  's1_sc4': scene(sec(s1, '장면'), 4),
  's2_title': re.sub(r'\s*\(.*\)$', '', s2.splitlines()[0].lstrip('# ')),
  's2_frame': re.sub(r'\s+', ' ', sec(s2, '덮어씌운 틀')).replace('[형식 패러디]', '').strip(),
  's2_sc4': '캐스터: "슈팅 각도 재다가… 접습니다!"',
  'sel': [re.sub(r'^\s*-\s*', '', l) for l in b3.splitlines() if re.match(r'\s+- (관객 상황|제품 자리|결말 방향)', l)],
  'unmet': '없음',
  'ad_title': ad.splitlines()[0].lstrip('# '),
  'ad_concept': re.sub(r'\s+', ' ', sec(ad, '전체 컨셉')),
  'ad_scenes': [scene(sec(ad, '장면 단위 기술'), n) for n in range(1, 9)],
  'judge_claude': re.search(r'\*\*claude B3 틀 있음 \(V184\)\*\*.*?\n- Claude P: (.*?)\n', judges, re.S).group(1),
  'judge_gpt': re.search(r'\*\*claude B3 틀 있음 \(V184\)\*\*.*?\n- GPT P: (.*?)\n', judges, re.S).group(1),
  'human': re.search(r'^H965: P — (.*)$', human2, re.M).group(1),
  # 첫 화면의 브리프 6개 (본 실험에 쓴 브리프). 데모는 B3만 재생한다.
  'briefs': [],
}
for f in sorted(os.listdir(os.path.join(ROOT, 'runs/06_main/briefs'))):
    t = R('runs/06_main/briefs/' + f)
    D['briefs'].append({'code': f[:2], 'title': t.splitlines()[0].lstrip('# ')[3:],
                        'goal': re.search(r'광고 목적: (.*)', t).group(1)})
# 실행 화면 로그: 본 실험에서 실제로 한 작업 순서(파일 이름·모델·장면 수·사용한 광고화 방식은 기록 그대로)
D['logs'] = {
  's1': ['model claude-opus-5-5 · 1단 일상극', 'read skills/stage1_sketch/SKILL.md', '소재 묶음: 돈 (브리프 없음)']
        + ['장면 쓰는 중 %d/8' % i for i in range(1, 9)] + ['결말 한 줄 쓰는 중', 'save library/S1_A.md  「정산 독촉」'],
  's2': ['model claude-opus-5-5 · 2단 컨셉 입히기', 'read skills/stage2_overlay/SKILL.md', 'read library/S1_A.md',
         '컨셉 종류: 형식 패러디 → 스포츠 중계 / 홈쇼핑 생방송 중 선택', '선택: 스포츠 중계',
         '장면마다 대사·소품·행동을 중계의 말로 옮기는 중', '장르 규칙 점검 표 채우는 중', 'save library/S2_A.md  「정산 더비」'],
  's3': ['model claude-opus-5-5 · 3단 극 고르기', 'read briefs/B3_splitpay.md', 'read library/ 컨셉 입힌 극 12편',
         '기준 확인: 관객 상황 · 제품 자리 · 결말 방향', '고른 극: S2_A 「정산 더비」', '못 채운 기준: 없음',
         'model claude-opus-5-5 · 3단 광고안', 'read skills/stage3_ad/SKILL.md', '광고화 방식: 1 · 2 · 3 · 4 · 6']
        + ['장면 쓰는 중 %d/8' % i for i in range(1, 9)] + ['사실/창작 구분표 쓰는 중', 'save ad/B3/AD_S2.md  「%s」' % ad.splitlines()[0].lstrip('# ')],
  'board': ['광고안 8장면 → 발표용 콘티 6칸', 'load img/s1.jpg … s5.jpg  (제미나이로 미리 그린 그림)', '엔드 카드 만드는 중'],
  'judge': ['장면 글만 판정자에게 전달 (브리프·모델·컨셉 유무는 숨김)', 'Claude 판정자 실행 중', '→ P', 'GPT 판정자 실행 중', '→ P', '사람 평가자 기록 불러오는 중', '→ P'],
}
assert all(n in ad for n in ['방식 1', '방식 2', '방식 3', '방식 4', '방식 6']) and '방식 5' not in ad
assert 'S2_A' in b3 and '못 채운 기준: 없음' in R('runs/07_claude/ad/B3/AD_S2.md')
assert D['s2_sc4'].split('"')[1] in s2
# 콘티 6칸: 발표용 각색. (그림, 전광판, 장면 설명, 자막)
D['board'] = [
  ['img/s1.jpg', '0 : 0', '고깃집에서 하은이 셋의 밥값을 먼저 계산한다.', '캐스터: "자, 고깃집 계산대 앞! 하은 선수가 카드를 꺼냅니다!"'],
  ['img/s2.jpg', '0 : 0', '며칠 뒤에도 정산이 안 왔다. 하은이 "태오야 혹시 어제 정산"까지 쳤다가 지운다.', '캐스터: "슈팅 각도 재다가… 접습니다!"'],
  ['img/s3.jpg', '0 : 0', '돈 얘기를 못 꺼내는 순간을 중계진이 결정적 찬스처럼 해설한다.', '해설위원: "말로 차려니 각도가 안 나오죠. 링크는 각도를 안 잽니다."'],
  ['img/s4.jpg', '1 : 0', '하은이 말 대신 나눠페이 정산 링크를 보낸다. 송금 완료 알림이 온다.', '캐스터: "말 대신 링크! 골~!"'],
  ['img/s5.jpg', '1 : 1', '태오의 답장: "아 맞다 ㅋㅋ" 그리고 똑같은 정산 링크. "너도 저번 여행 정산 안 보내줬더라고"', '캐스터: "역습! 같은 링크로 동점골입니다!"'],
  ['', '1 : 1', '', ''],
]
html = open(os.path.join(ROOT, 'prompts/demo/storyboard_template.html'), encoding='utf-8').read().replace('/*DATA*/null', json.dumps(D, ensure_ascii=False))
out = os.path.join(ROOT, 'demo/storyboard/index.html')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out)
