"""발표용 데모: 실제 파이프라인 순서대로 재생한다. 브리프 없이 ① 일상극 → ② 컨셉 입히기로 이야기 창고(24편)를 미리 쌓고,
브리프가 오면 ② 극 고르기 → 광고안(.md) → ③ 검증. 본 실험(run 07) 기록을 그대로 쓴다.
Usage: python3 prompts/demo/build_storyboard.py   → demo/storyboard/index.html (서버 없이 더블클릭으로 열림)

- 사례 2개: B3 정산 앱(claude, 「정산 더비」)이 기본, B4 배달 치킨(gpt, 「혼자 들려던 명은 거둔다」)이 백업.
  둘 다 사람·Claude 판정자·GPT 판정자 셋 모두 P를 준 컨셉 있는 광고안이다(runs/07_eval).
- 브리프, 일상극, 컨셉 극, 극 고르기, 광고안 원문, 판정 이유는 run 07 파일에서 그대로 읽는다.
- 사람 평가는 화면에서 입력한다. '실험 기록 불러오기'를 누르면 실제 평가자 답이 들어간다.
- 콘티(B3만)는 맨 끝의 참고 자료. 실제 광고안(8장면, 0:1 자책골)을 발표용으로 줄여 각색한 것이고 그림은 제미나이로 그렸다. 실험·평가에는 쓰지 않았다.
"""
import html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
R = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
ws = lambda s: re.sub(r'\s+', ' ', s).strip()

def sec(t, head):
    m = re.search(r'^## ' + head + r'[^\n]*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return m.group(1).strip()

def scene(t, n):
    m = re.search(r'^\s*%d\. (.*?)(?=^\s*%d\. |^## |\Z)' % (n, n + 1), t, re.S | re.M)
    return ws(m.group(1))

def n_scenes(t):
    return len(re.findall(r'^\d+\. ', sec(t, '장면'), re.M))

# ---------- 마크다운 → HTML (광고안 파일에 실제로 쓰인 문법만) ----------
def inline(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s, quote=False))

def md_to_html(t):
    out, lines, i = [], t.splitlines(), 0
    while i < len(lines):
        l = lines[i]
        if not l.strip(): i += 1; continue
        if l.startswith('# '): out.append('<h1>%s</h1>' % inline(l[2:])); i += 1; continue
        if l.startswith('## '): out.append('<h2 id="h_%s">%s</h2>' % (re.sub(r'\W', '', l[3:]), inline(l[3:]))); i += 1; continue
        if l.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', c) for c in cells): rows.append(cells)
                i += 1
            out.append('<table><tr>%s</tr>%s</table>' % (''.join('<th>%s</th>' % inline(c) for c in rows[0]),
                       ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in rows[1:])))
            continue
        m = re.match(r'^(\d+)\. (.*)', l)
        if m:  # 장면: 번호 줄 + 빈 줄 전까지 이어지는 줄
            body = [m.group(2)]; i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r'^(\d+\. |## |- |\|)', lines[i]):
                body.append(lines[i].strip()); i += 1
            out.append('<div class="scn"><span class="n">%s</span><div>%s</div></div>' % (m.group(1), '<br>'.join(inline(b) for b in body)))
            continue
        if re.match(r'^\s*- ', l):
            items = []
            while i < len(lines) and re.match(r'^\s*- ', lines[i]):
                d = len(re.match(r'^(\s*)', lines[i]).group(1)) // 2
                items.append('<li class="d%d">%s</li>' % (d, inline(re.sub(r'^\s*- ', '', lines[i])))); i += 1
            out.append('<ul>%s</ul>' % ''.join(items)); continue
        out.append('<p>%s</p>' % inline(l.strip())); i += 1
    return '\n'.join(out)

# ---------- 브리프 6개: 입력란 6칸으로 나눈다 ----------
def brief_fields(t):
    title = t.splitlines()[0].lstrip('# ')
    goal = re.search(r'광고 목적: (.*)', t).group(1)
    prod = re.search(r'(?:제품|캠페인): (.*)', t).group(1)
    d = [x.strip() for x in re.search(r'방향성: (.*)', t).group(1).split(' / ')]
    assert len(d) == 6 and d[4].startswith('넣을 것') and d[5].startswith('넣지 말 것'), (title, d)
    return {'name': title[3:], 'product': prod, 'goal': goal, 'target': d[3], 'media': '%s · %s' % (d[2], d[1]),
            'memo': '톤: %s\n%s\n%s' % (d[0], d[4], d[5])}

briefs = []
for f in sorted(os.listdir(os.path.join(ROOT, 'runs/06_main/briefs'))):
    t = R('runs/06_main/briefs/' + f)  # run 07도 같은 브리프 파일을 썼다
    briefs.append({'code': f[:2], 'file': 'briefs/' + f, 'raw': t.strip(), 'fields': brief_fields(t)})

judges = R('runs/07_eval/judges.md')
def judge(key):
    blk = re.search(r'\*\*%s\*\*(.*?)(?=\n\*\*|\Z)' % re.escape(key), judges, re.S).group(1)
    return {w: re.search(r'- %s (P|NP): (.*)' % w, blk).groups() for w in ('Claude', 'GPT')}

def human(rater, code):
    m = re.search(r'^%s: (P|NP)(?: — (.*))?$' % code, R('runs/07_eval/human/answers/%s.md' % rater), re.M)
    return {'v': m.group(1), 'c': m.group(2) or '', 'who': '%s · %s' % (rater, code)}

def sojae_of(run, f):  # 1단 프롬프트에 준 소재 묶음 (2단은 같은 글자의 1단 것)
    m = re.search(r'소재 묶음 for you: \*\*(.+?)\*\*', R('runs/%s/prompts/stage1_%s.txt' % (run, f[3])))
    return m.group(1)

def frame_type_of(run, f):  # 2단 프롬프트에 준 컨셉 종류 (형식 패러디 / 세계 치환 / 역할 치환)
    return re.search(r'Frame type: \*\*(.+?)\*\*', R('runs/%s/prompts/stage2_%s.txt' % (run, f[3]))).group(1)

def build_case(code, model, tool, run, s1f, s2f, adf, sojae, s1_no, pair, s2_concept, frame_pick, methods, unmet, hum, jkey, board):
    s1, s2, ad = R('runs/%s/library/%s' % (run, s1f)), R('runs/%s/library/%s' % (run, s2f)), R('runs/%s/ad/%s/%s' % (run, code, adf))
    selection = R('runs/%s/selection.md' % run)
    b = sec(selection, code)
    assert s2f[:-3] in b and s1f[3:5] == s2f[3:5] and sojae_of(run, s1f) == sojae and frame_pick[0].startswith(frame_type_of(run, s2f))
    assert all(x in R('runs/%s/prompts/stage2_%s.txt' % (run, s2f[3])) for x in frame_pick[0].split(' → ')[1].replace(' 중 하나', '').split(' / '))
    for q in pair[0][2:]: assert q in s1, q
    for q in pair[1][2:]: assert q in s2, q
    assert unmet in ad and all(m in ad for m in methods[1])
    j = judge(jkey)
    assert j['Claude'][0] == 'P' and j['GPT'][0] == 'P'
    ad_title = ad.splitlines()[0].lstrip('# ')
    na = len(re.findall(r'^\d+\. ', sec(ad, '장면 단위 기술'), re.M))
    s1_title, s2_title = s1.splitlines()[0].lstrip('# '), re.sub(r'\s*\(.*\)$', '', s2.splitlines()[0].lstrip('# '))
    return {
        'code': code, 'model': model, 'tool': tool,
        's1_title': s1_title, 's1_sojae': sojae, 's1_end': ws(sec(s1, '결말 한 줄')), 's1_no': s1_no, 's1_sc': scene(sec(s1, '장면'), s1_no),
        's1_file': 'library/' + s1f, 's1_html': md_to_html(s1), 's2_file': 'library/' + s2f, 's2_html': md_to_html(s2),
        'lib': {st: [{'id': f[:-3], 'title': R('runs/%s/library/%s' % (run, f)).splitlines()[0].lstrip('# '), 'sojae': sojae_of(run, f), 'ftype': frame_type_of(run, f),
                      'html': md_to_html(R('runs/%s/library/%s' % (run, f)))}
                     for f in sorted(os.listdir(os.path.join(ROOT, 'runs', run, 'library'))) if f.startswith(st.upper() + '_')]
                for st in ('s1', 's2')},
        'pick': s2f[:-3], 'example': s1f[:-3], 'frame_name': frame_pick[1], 'frame_type': frame_type_of(run, s2f),
        's2_title': s2_title, 's2_concept': s2_concept, 'pair': pair,
        'sel': [re.sub(r'^\s*-\s*', '', l) for l in b.splitlines() if re.match(r'\s+- (관객 상황|제품 자리|결말 방향)', l)],
        'unmet': re.search(r'못 채운 기준: (.*)', b).group(1).rstrip('.'),
        'ad_title': ad_title, 'ad_concept': ws(sec(ad, '전체 컨셉')), 'ad_file': 'ad/%s/%s' % (code, adf),
        'ad_md': ad, 'ad_html': md_to_html(ad),
        'judge_claude': j['Claude'][1], 'judge_gpt': j['GPT'][1], 'human': hum, 'board': board,
        # 실행 화면 로그: 본 실험에서 실제로 한 작업 순서(파일 이름·모델·장면 수·소재·컨셉 후보·광고화 방식은 기록 그대로)
        'logs': {
            's1': ['model %s · 1단 일상극 · 소재 묶음 12개 × 1편 (브리프 없음)' % model, 'read skills/stage1_sketch/SKILL.md']
                  + ['save library/%s.md  · %s  「%s」' % (f[:-3], sojae_of(run, f), R('runs/%s/library/%s' % (run, f)).splitlines()[0].lstrip('# '))
                     for f in sorted(os.listdir(os.path.join(ROOT, 'runs', run, 'library'))) if f.startswith('S1_')]
                  + ['이야기 창고에 일상극 12편 저장'],
            's2': ['model %s · 2단 컨셉 입히기 · 일상극 12편마다 컨셉 1개 (브리프 없음)' % model, 'read skills/stage2_overlay/SKILL.md']
                  + ['save library/%s.md  · %s  「%s」' % (f[:-3], frame_type_of(run, f), R('runs/%s/library/%s' % (run, f)).splitlines()[0].lstrip('# '))
                     for f in sorted(os.listdir(os.path.join(ROOT, 'runs', run, 'library'))) if f.startswith('S2_')]
                  + ['이야기 창고에 컨셉 입힌 극 12편 저장'],
            's3': ['model %s · 3단 극 고르기' % model, 'read briefs/%s' % [x['file'] for x in briefs if x['code'] == code][0][7:],
                   'read library/ 일상극 12편 + 컨셉 입힌 극 12편', '기준 확인: 관객 상황 · 제품 자리 · 결말 방향',
                   '고른 극: %s 「%s」' % (s2f[:-3], s2_title), '못 채운 기준: %s' % unmet],
            'ad': ['model %s · 3단 광고안' % model, 'read skills/stage3_ad/SKILL.md', 'read selection.md (%s 선택 근거)' % code,
                   '광고화 방식: %s' % methods[0]]
                  + ['장면 쓰는 중 %d/%d' % (i, na) for i in range(1, na + 1)]
                  + ['제작 메모 · 광고 필드 쓰는 중', '사실/창작 구분표 쓰는 중', 'save ad/%s/%s  「%s」' % (code, adf, ad_title)],
            'judge': ['장면 글만 판정자에게 전달 (브리프·모델·컨셉 유무는 숨김)', 'Claude 판정자 실행 중', '→ P', 'GPT 판정자 실행 중', '→ P'],
        },
    }

cases = {
  'B3': build_case('B3', 'claude-opus-5-5', 'Claude Code', '07_claude', 'S1_A.md', 'S2_A.md', 'AD_S2.md', '돈', 4,
      [['일상극 4장', '하은이 "태오야 혹시 어제 정산"까지 쳤다가 전부 지운다.', '태오야 혹시 어제 정산'],
       ['컨셉 입힌 4장', '같은 행동 위에 캐스터: "슈팅 각도 재다가… 접습니다!"', '슈팅 각도 재다가… 접습니다!']],
      ws(sec(R('runs/07_claude/library/S2_A.md'), '덮어씌운 틀')).replace('[형식 패러디]', '').strip(),
      ['형식 패러디 → 스포츠 중계 / 홈쇼핑 생방송 중 하나', '스포츠 중계'],
      ['1 · 2 · 3 · 4 · 6', ['방식 1', '방식 2', '방식 3', '방식 4', '방식 6']], '없음',
      human('평가자2', 'H965'), 'claude B3 틀 있음 (V184)',
      [['img/s1.jpg', '고깃집에서 하은이 셋의 밥값을 먼저 계산한다.'],
       ['img/s2.jpg', '며칠 뒤에도 정산이 안 왔다. "태오야 혹시 어제 정산"까지 쳤다가 지운다.'],
       ['img/s3.jpg', '말을 못 꺼내는 순간을 중계진이 결정적 찬스처럼 해설한다.'],
       ['img/s4.jpg', '말 대신 나눠페이 정산 링크. 송금 완료 알림이 온다. (1 : 0)'],
       ['img/s5.jpg', '태오의 답장과 똑같은 정산 링크. "너도 저번 여행 정산 안 보내줬더라고" (1 : 1)'],
       ['', '엔드 카드: 돈 얘기, 꺼내기 어색할 땐 링크로. 나눠페이']]),
  'B4': build_case('B4', 'gpt-6-astra', 'Codex CLI', '07_gpt', 'S1_F.md', 'S2_F.md', 'AD_S2.md', '연애', 5,
      [['일상극 1장', '민석: "다음 주 토요일에 또 볼래요?"', '다음 주 토요일에 또 볼래요?'],
       ['컨셉 입힌 1장', '민석: "전하, 다음 주 토요일에 다시 알현을 청해도 되겠사옵니까?"', '전하, 다음 주 토요일에 다시 알현을 청해도 되겠사옵니까?']],
      ws(sec(R('runs/07_gpt/library/S2_F.md'), '소재')),
      ['역할 치환 → 재난 영화 / 사극 궁중물 중 하나', '사극 궁중물'],
      ['1 · 3 · 4 · 6', ['1·3·4·6번']], '관객 상황 일부 / 제품 자리 일부 / 결말 방향 일부',
      human('평가자2', 'H376'), 'gpt B4 틀 있음 (V121)', None),
}
assert '스포츠 중계' in R('runs/07_claude/prompts/stage2_A.txt') and '사극 궁중물' in R('runs/07_gpt/prompts/stage2_F.txt')
assert '**연애**' in R('runs/07_gpt/prompts/stage1_F.txt') and '**돈**' in R('runs/07_claude/prompts/stage1_A.txt')

D = {'briefs': briefs, 'cases': cases}
html_out = open(os.path.join(ROOT, 'prompts/demo/storyboard_template.html'), encoding='utf-8').read() \
    .replace('/*DATA*/null', json.dumps(D, ensure_ascii=False).replace('</', '<\\/'))
out = os.path.join(ROOT, 'demo/storyboard/index.html')
open(out, 'w', encoding='utf-8').write(html_out)
print('wrote', out)
