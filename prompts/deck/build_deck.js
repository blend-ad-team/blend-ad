// 발표 자료(16장, 15분 중 시연 3분+) — pptxgenjs로 만들고 Google Drive에서 Google 슬라이드로 변환한다.
// Usage: NODE_PATH=<pptxgenjs가 설치된 node_modules> node build_deck.js <repo_root> <out.pptx>
// 숫자는 모두 runs/07_eval·runs/extra_m_claude의 결과 파일에서 온 것. 이미지 칸은 회색 점선 상자로 비워 둔다.
const pptxgen = require('pptxgenjs');
const path = require('path');
const root = process.argv[2], out = process.argv[3];
const pres = new pptxgen();
pres.layout = 'LAYOUT_16x9'; // 10 x 5.625 in
pres.title = '일상극에 틀을 씌운 광고, 에이전트가 만들 수 있을까';
const F = 'Noto Sans KR';
const K = { bg: 'FAFAFA', ink: '1D1D1F', quiet: '6B6B6B', line: 'E0E0E0', accent: 'E4572E', accentBg: 'FCE9E3',
  dark: '1D1D1F', slot: 'EFEFEF', slotLine: 'B5B5B5', good: '2E7D4F', goodBg: 'E3F2E8', bad: 'B3261E', badBg: 'F9E3E1', grey: 'A8A8A8' };
pres.theme = { headFontFace: F, bodyFontFace: F };
pres.defineSlideMaster({ title: 'LIGHT', background: { color: K.bg },
  slideNumber: { x: 9.25, y: 5.22, w: 0.5, h: 0.3, fontFace: F, fontSize: 10, color: K.quiet, align: 'right' } });
pres.defineSlideMaster({ title: 'DARK', background: { color: K.dark } });

const T = (s, text, o = {}) => s.addText(text, Object.assign({ fontFace: F, color: K.ink, isTextBox: true, margin: 0, valign: 'top' }, o));
const title = (s, text) => T(s, text, { x: 0.5, y: 0.32, w: 9, h: 0.85, fontSize: 22, bold: true });
const foot = (s, text) => T(s, text, { x: 0.5, y: 5.18, w: 8.5, h: 0.3, fontSize: 10, color: K.quiet });
const box = (s, x, y, w, h, fill, lineColor) => s.addShape(pres.shapes.ROUNDED_RECTANGLE,
  { x, y, w, h, rectRadius: 0.08, fill: { color: fill }, line: lineColor ? { color: lineColor, width: 1 } : { type: 'none' } });
// 이미지 칸: 회색 점선 상자 + 무엇을 넣을지
const slot = (s, x, y, w, h, head, detail) => {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: K.slot }, line: { color: K.slotLine, width: 1, dashType: 'dash' } });
  T(s, [{ text: '이미지 칸', options: { bold: true, fontSize: 11, color: K.quiet, breakLine: true } },
        { text: head, options: { fontSize: 11, color: K.ink, breakLine: true } },
        { text: detail, options: { fontSize: 10, color: K.quiet } }],
    { x: x + 0.12, y: y + 0.1, w: w - 0.24, h: h - 0.2, align: 'center', valign: 'middle' });
};
const pill = (s, x, y, v) => { const P = v === 'P';
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 0.55, h: 0.3, rectRadius: 0.15, fill: { color: P ? K.goodBg : K.badBg }, line: { type: 'none' } });
  T(s, v, { x, y, w: 0.55, h: 0.3, fontSize: 12, bold: true, color: P ? K.good : K.bad, align: 'center', valign: 'middle' }); };
const bullets = (items, o = {}) => items.map((t, i) => ({ text: t, options: Object.assign({ bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6 }, o) }));

// 1. 표지
{ const s = pres.addSlide({ masterName: 'DARK' });
  T(s, '일상극에 틀을 씌운 광고,\n에이전트가 만들 수 있을까', { x: 0.7, y: 1.5, w: 8.6, h: 1.6, fontSize: 34, bold: true, color: 'FFFFFF' });
  T(s, '3단계 에이전트 파이프라인과 사람 개입 지점', { x: 0.7, y: 3.15, w: 8.6, h: 0.5, fontSize: 18, color: 'D0D0D0' });
  T(s, 'ENG3510 기말 프로젝트 · 이름 · 학번', { x: 0.7, y: 4.5, w: 8.6, h: 0.4, fontSize: 13, color: K.grey });
  s.addNotes('인사. 유튜브 스케치 채널 띱의 형식을 에이전트로 따라 해서 광고 기획안을 만들 수 있는지, 안 된다면 사람은 어디에 필요한지를 실험했습니다. (20초)'); }

// 2. 띱 소개
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '띱은 평범한 하루에 다른 형식을 씌워 웃긴다');
  T(s, [
    { text: '일상', options: { bold: true, color: K.quiet, fontSize: 12, breakLine: true } },
    { text: '작은 사무실에서 병원 주문 전화를 받는 하루', options: { fontSize: 15, breakLine: true, paraSpaceAfter: 10 } },
    { text: '틀', options: { bold: true, color: K.accent, fontSize: 12, breakLine: true } },
    { text: '모기가 사람 대신 헌혈하는 \'모기헌혈 본부\'', options: { fontSize: 15, breakLine: true, paraSpaceAfter: 10 } },
    { text: '끝', options: { bold: true, color: K.quiet, fontSize: 12, breakLine: true } },
    { text: '적십자 헌혈 캠페인 문구로 닫힌다. 같은 형식이 광고에도 쓰인다', options: { fontSize: 15 } }],
    { x: 0.5, y: 1.35, w: 3.6, h: 3.6 });
  slot(s, 4.4, 1.35, 2.6, 1.7, '일상처럼 보이는 첫 장면', '「모기헌혈본부」 0~14초 · 사무실 전화');
  slot(s, 7.15, 1.35, 2.35, 1.7, '틀이 드러나는 순간', '2~4초 · 벽의 표창장 클로즈업');
  slot(s, 4.4, 3.2, 5.1, 1.75, '광고로 닫히는 끝 장면', '235~239초 · 손등 자국이 적십자 마크로 바뀜');
  foot(s, '출처: 유튜브 채널 \'띱\' 「모기헌혈본부」 · 이 보고서에서는 덮어씌운 형식을 \'틀\'이라고 부른다');
  s.addNotes('띱 영상의 공통점: 평범한 하루 위에 다른 형식을 덮어씌운다. 예시는 모기헌혈본부. 사무실 전화 장면처럼 시작하지만 표창장 한 장으로 모기가 헌혈하는 세계라는 게 드러나고, 마지막은 적십자 헌혈 캠페인으로 끝난다. 이 덮어씌운 형식을 틀이라고 부르겠습니다. (50초)'); }

// 3. 틀의 세 종류
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '틀은 형식, 세계, 역할 중 무엇을 바꾸느냐로 나뉜다');
  const cols = [
    ['형식 패러디', '보여 주는 방식', '이야기는 그대로, 해설·중계·자막이 바깥에서 붙는다', '대학 소문이 퍼지는 속도를 우주 과학 다큐로 해설', '「대학소문」 0초 · 우주의 지구 + 노란 해설 자막'],
    ['세계 치환', '세상의 규칙', '인물은 그대로, 이상한 설정을 모두가 당연하게 여긴다', '모기가 사람 대신 헌혈하는 세계', '「모기헌혈본부」 15~31초 · 양봉 모자를 쓰고 "A형 빠신 분들 이쪽으로"'],
    ['역할 치환', '인물의 역할', '세상은 현실 그대로, 인물만 영화 속 인물처럼 행동한다', '월급이 사라진 직장인이 기억 잃은 탐정이 된다', '「내월급이사라졌다」 158~186초 · 영수증을 증거판에 붙이는 직장인']];
  cols.forEach(([h, what, rule, ex, cap], i) => { const x = 0.5 + i * 3.07;
    slot(s, x, 1.3, 2.86, 1.55, h + ' 장면', cap);
    T(s, h, { x, y: 2.98, w: 2.86, h: 0.36, fontSize: 16, bold: true, color: K.accent });
    T(s, [{ text: '바뀌는 것: ' + what, options: { bold: true, fontSize: 13, breakLine: true } },
          { text: rule, options: { fontSize: 12, breakLine: true, paraSpaceAfter: 4 } },
          { text: '예) ' + ex, options: { fontSize: 12, color: K.quiet } }], { x, y: 3.38, w: 2.86, h: 1.6 }); });
  foot(s, '출처: 유튜브 채널 \'띱\' 영상 레코드(사람 검수). 우리 결과물 예: 「정산 더비」(축구 중계) · 「깐깐 경보」(기분 기상 특보) · 「탈옥」(탈옥수가 된 인턴)');
  s.addNotes('틀은 무엇을 바꾸느냐로 나뉜다. 형식 패러디는 보여 주는 방식, 세계 치환은 세상의 규칙, 역할 치환은 인물의 역할을 바꾼다. 송년회 좀비도 역할 치환이지만 좀비 세계가 화면에 나와 헷갈려서, 현실 그대로인 「내월급이사라졌다」를 예로 들었다. (50초)'); }

// 4. 질문
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '두 가지를 물었다');
  [['1', '세 단계로 나눈 에이전트 파이프라인이 사람이 보기에 쓸 만한 광고안을 내는가?'],
   ['2', '내지 못한다면, 문제는 어느 단계에서 생기고 사람은 어디에 개입해야 하는가?']].forEach(([n, q], i) => {
    const y = 1.6 + i * 1.5;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y, w: 0.8, h: 0.8, fill: { color: K.accent }, line: { type: 'none' } });
    T(s, n, { x: 0.6, y, w: 0.8, h: 0.8, fontSize: 26, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
    T(s, q, { x: 1.7, y: y + 0.05, w: 7.7, h: 0.9, fontSize: 20, valign: 'middle' }); });
  s.addNotes('질문은 두 개. 첫째, 이 형식을 단계로 나눈 에이전트가 쓸 만한 광고안을 내는가. 둘째, 안 된다면 어디서 문제가 생기고 사람은 어디에 개입해야 하는가. (30초)'); }

// 5. 데이터에서 스킬로
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '띱 영상 16편에서 에이전트용 스킬 3개를 뽑았다');
  const steps = [['16편', '1차 선별', '틀이 있는가, 광고가 있는가'], ['7편', '장면 레코드', '사람이 검수한 장면 기록'], ['3개', '스킬', '1단 일상극 · 2단 틀 · 3단 광고화']];
  steps.forEach(([big, h, d], i) => { const x = 0.5 + i * 3.1;
    box(s, x, 1.4, 2.7, 1.9, 'FFFFFF', K.line);
    T(s, big, { x: x + 0.25, y: 1.55, w: 2.2, h: 0.75, fontSize: 36, bold: true, color: K.accent });
    T(s, h, { x: x + 0.25, y: 2.32, w: 2.2, h: 0.4, fontSize: 16, bold: true });
    T(s, d, { x: x + 0.25, y: 2.72, w: 2.3, h: 0.5, fontSize: 13, color: K.quiet });
    if (i < 2) s.addShape(pres.shapes.LINE, { x: x + 2.75, y: 2.35, w: 0.3, h: 0, line: { color: K.grey, width: 1.5, endArrowType: 'triangle' } }); });
  box(s, 0.5, 3.6, 9.0, 1.3, K.accentBg);
  T(s, [{ text: '영상 분석을 AI에 맡겼더니 설정을 지어냈다', options: { bold: true, fontSize: 15, breakLine: true } },
        { text: '소리 없이 프레임만 본 에이전트가 대사 한 줄에서 "동생 이름이 스마일"이라는 설정을 만들었다. 그래서 레코드는 사람이 검수했다(확인 항목 37개). 이 작업의 첫 사람 개입 지점이다.', options: { fontSize: 13 } }],
    { x: 0.75, y: 3.75, w: 8.5, h: 1.05 });
  s.addNotes('영상 16편에서 틀이 있는 7편을 골라 장면 레코드로 옮겼고, 여기서 스킬 3개를 뽑았다. 처음에는 영상 분석도 AI에게 맡겼는데 설정을 지어내서, 레코드는 사람이 검수했다. (40초)'); }

// 6. 파이프라인
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '극은 브리프 전에 미리 만들고, 브리프가 오면 고른다');
  const node = (x, y, w, h, t1, t2, hl) => { box(s, x, y, w, h, hl ? K.accentBg : 'FFFFFF', hl ? K.accent : K.line);
    T(s, [{ text: t1, options: { bold: true, fontSize: 14, breakLine: true } }, { text: t2, options: { fontSize: 11, color: K.quiet } }],
      { x, y: y + 0.12, w, h: h - 0.2, align: 'center', valign: 'middle' }); };
  const arrow = (x, y, w, h) => s.addShape(pres.shapes.LINE, { x, y, w, h, line: { color: K.grey, width: 1.5, endArrowType: 'triangle' } });
  node(0.5, 1.45, 1.9, 0.85, '1단 일상극', '브리프 없이');
  node(2.75, 1.45, 1.9, 0.85, '2단 틀 씌우기', '틀 하나');
  node(5.0, 1.45, 1.9, 0.85, '라이브러리', '극 12편 + 틀 판 12편');
  node(7.6, 0.95 + 0.0, 1.9, 0.6, '브리프', '', false);
  node(7.6, 1.85, 1.9, 0.85, '3단 극 고르기', '못 채운 기준 기록');
  node(7.6, 3.0, 1.9, 0.85, '3단 광고안', '장면 단위 기술');
  arrow(2.4, 1.87, 0.35, 0); arrow(4.65, 1.87, 0.35, 0); arrow(6.9, 1.95, 0.7, 0.3); arrow(8.55, 1.55, 0, 0.3); arrow(8.55, 2.7, 0, 0.3);
  [['단순화와 모듈화', '창작을 작은 일 세 개로 나누고, 극은 여러 광고에 다시 쓴다'],
   ['문제 단계 짚기', '단계마다 파일이 남아 문제가 처음 생긴 곳을 찾을 수 있다'],
   ['그 단계만 고치기', '전체를 다시 하지 않고 문제 단계만 고치거나 사람이 확인한다']].forEach(([h, d], i) => { const x = 0.5 + i * 2.37;
    s.addShape(pres.shapes.OVAL, { x, y: 4.0, w: 0.36, h: 0.36, fill: { color: K.accent }, line: { type: 'none' } });
    T(s, String(i + 1), { x, y: 4.0, w: 0.36, h: 0.36, fontSize: 13, bold: true, color: 'FFFFFF', align: 'center', valign: 'middle' });
    T(s, [{ text: h, options: { bold: true, fontSize: 13, breakLine: true } }, { text: d, options: { fontSize: 11, color: K.quiet } }], { x: x + 0.45, y: 3.95, w: 1.85, h: 1.15 }); });
  s.addNotes('1단은 브리프 없이 평범한 하루를 쓰고, 2단은 거기에 틀을 씌워 라이브러리를 채운다. 브리프가 오면 3단이 맞는 극을 고르고 광고안으로 바꾼다. 세 단계로 나눈 이유는 세 가지: 단순화와 재사용, 문제가 생긴 단계를 짚을 수 있고, 그 단계만 고칠 수 있다. (60초)'); }

// 7. 시험 가동
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '시험 가동 다섯 번에서 사람이 짚은 문제로 스킬을 고쳤다');
  [['틀의 규칙을 지어냄', '"결투 전야엔 혼자 마시지 않는다" 같은 가짜 서부극 관습', '관객이 이미 아는 장르 규칙만 쓰고 근거 작품을 적게 함'],
   ['결말이 두 가지로 읽힘', '결말의 이유를 화면 밖으로 빼서 보답인지 도발인지 모호', '결말의 뜻을 숨기지 말고 \'결말 한 줄\'을 적게 함'],
   ['틀이 말투만 바꿈', '"굳이 군대일 이유가 없다": 사건은 일상판과 똑같음', '틀을 벗기면 사라지는 사건이 없으면 다시 쓰게 함'],
   ['장르가 섞임', '법정 장면을 스포츠 캐스터가 중계함', '틀의 말을 하는 사람도 같은 장르로']].forEach(([h, p, f], i) => {
    const x = 0.5 + (i % 2) * 4.6, y = 1.35 + Math.floor(i / 2) * 1.75;
    box(s, x, y, 4.4, 1.55, 'FFFFFF', K.line);
    T(s, [{ text: h, options: { bold: true, fontSize: 15, breakLine: true } },
          { text: p, options: { fontSize: 12, color: K.quiet, breakLine: true, paraSpaceAfter: 4 } },
          { text: '→ ' + f, options: { fontSize: 12, color: K.ink } }], { x: x + 0.2, y: y + 0.15, w: 4.0, h: 1.3 }); });
  foot(s, '파일럿(05)에서는 사람이 극을 고르고 고쳤다. 그 결과로는 파이프라인 실력을 잴 수 없어 본 실험은 개입 없이 돌렸다');
  s.addNotes('본 실험 전에 다섯 번 돌려 보며 사람이 문제를 짚었고, 원인을 찾아 스킬 문장을 고쳤다. 대표적인 네 가지. 마지막 파일럿에서는 사람이 중간에 극을 고르고 고쳤는데, 그러면 파이프라인 실력을 잴 수 없어서 본 실험은 개입 없이 돌렸다. (50초)'); }

// 8. 본 실험 설정
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '본 실험: 사람 개입 없이 두 모델이 광고안 24편을 만들었다');
  [['2', '모델', 'claude-opus-5-5\ngpt-6-astra\n같은 스킬, 같은 지시문'], ['6', '브리프', '캔커피 · 도시락 · 정산 앱\n치킨 · 선크림 · 분리배출'],
   ['24', '광고안', '틀 있음 12 + 틀 없음 12\n(틀만 벗긴 비교판)'], ['2+2', '평가', '판정 에이전트 2종\n실험을 모르는 사람 2명']].forEach(([n, l, d], i) => {
    const x = 0.5 + i * 2.3;
    T(s, n, { x, y: 1.5, w: 2.1, h: 0.95, fontSize: 44, bold: true, color: K.accent });
    T(s, l, { x, y: 2.5, w: 2.1, h: 0.4, fontSize: 16, bold: true });
    T(s, d, { x, y: 2.95, w: 2.15, h: 0.8, fontSize: 12, color: K.quiet }); });
  box(s, 0.5, 4.0, 9.0, 0.95, 'FFFFFF', K.line);
  T(s, '평가자는 무작위 코드가 붙은 장면 글만 보고 P/NP를 냈다. 무슨 이야기인지 따라갈 수 있고, 무엇을 광고하는지 알겠고, 억지스러운 데가 없으면 P. 모델과 틀 유무는 모른다.',
    { x: 0.7, y: 4.1, w: 8.6, h: 0.8, fontSize: 13, valign: 'middle' });
  foot(s, '첫 시도(06)는 소재 목록에 파일럿 예시가 섞여 폐기했다. Gemini 판정은 사용량 한도로 3편에서 멈춰 비교에서 뺐다');
  s.addNotes('본 실험은 사람 개입 없이 Claude와 GPT가 같은 스킬로 전 과정을 돌렸다. 브리프 6개, 틀 있는 판과 틀만 벗긴 비교판을 합쳐 24편. 평가는 장면 글만 보고 세 가지 기준으로 P/NP. 평가자는 모델도 틀 유무도 모른다. (50초)'); }

// 9. 결과 1
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '사람은 24편 중 11편을 통과시켰고, 판정 에이전트는 5편에서 16편까지 갈렸다');
  T(s, 'P를 준 광고안 수 (24편 중)', { x: 0.5, y: 1.4, w: 5.5, h: 0.35, fontSize: 13, color: K.quiet });
  [['Claude 판정자', 16, K.grey], ['사람', 11, K.accent], ['GPT 판정자', 5, K.grey]].forEach(([lab, v, c], i) => {
    const y = 2.0 + i * 0.95, x0 = 1.95, full = 3.6;
    T(s, lab, { x: 0.5, y, w: 1.35, h: 0.6, fontSize: 14, bold: lab === '사람', align: 'right', valign: 'middle' });
    s.addShape(pres.shapes.RECTANGLE, { x: x0, y: y + 0.05, w: full * v / 24, h: 0.5, fill: { color: c }, line: { type: 'none' } });
    T(s, String(v), { x: x0 + full * v / 24 + 0.1, y, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: lab === '사람' ? K.accent : K.ink, valign: 'middle' }); });
  T(s, [{ text: '사람과 같은 판정', options: { bold: true, fontSize: 13, color: K.quiet, breakLine: true } },
        { text: 'Claude 판정자 15/24', options: { fontSize: 16, bold: true, breakLine: true } },
        { text: '사람보다 후함: 7편', options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
        { text: 'GPT 판정자 16/24', options: { fontSize: 16, bold: true, breakLine: true } },
        { text: '사람보다 박함: 7편', options: { fontSize: 13, breakLine: true, paraSpaceAfter: 10 } },
        { text: '판정자끼리 같은 판정 11/24', options: { fontSize: 16, bold: true, color: K.accent } }],
    { x: 6.3, y: 1.5, w: 3.3, h: 3.4 });
  foot(s, '사람 평가자 2명이 각 12편. 같은 이야기의 두 판(틀 있음/없음)은 서로 다른 사람이 봤다');
  s.addNotes('사람은 24편 중 11편을 통과시켰다. 판정 에이전트는 판정자에 따라 크게 갈렸다. Claude는 16편, GPT는 5편. 사람과 맞힌 수는 15, 16으로 비슷하지만 틀리는 방향이 반대고, 두 판정자끼리는 절반도 안 맞았다. (50초)'); }

// 10. 결과 2
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '틀이 광고를 낫게 만든다는 근거는 없었다');
  T(s, 'P를 준 광고안 수 (조건마다 12편 중)', { x: 0.5, y: 1.4, w: 5.5, h: 0.35, fontSize: 13, color: K.quiet });
  const base = 4.35, unit = 0.22;
  s.addShape(pres.shapes.LINE, { x: 0.6, y: base, w: 5.3, h: 0, line: { color: K.line, width: 1 } });
  [['사람', 4, 7], ['Claude 판정자', 8, 8], ['GPT 판정자', 3, 2]].forEach(([lab, a, b], i) => {
    const gx = 0.75 + i * 1.75;
    [[a, K.accent], [b, K.grey]].forEach(([v, c], j) => { const x = gx + j * 0.68;
      s.addShape(pres.shapes.RECTANGLE, { x, y: base - v * unit, w: 0.6, h: v * unit, fill: { color: c }, line: { type: 'none' } });
      T(s, String(v), { x, y: base - v * unit - 0.36, w: 0.6, h: 0.32, fontSize: 15, bold: true, align: 'center', valign: 'bottom' }); });
    T(s, lab, { x: gx - 0.15, y: base + 0.08, w: 1.58, h: 0.35, fontSize: 13, bold: lab === '사람', align: 'center' }); });
  s.addShape(pres.shapes.RECTANGLE, { x: 1.6, y: 4.88, w: 0.18, h: 0.18, fill: { color: K.accent }, line: { type: 'none' } });
  T(s, '틀 있음', { x: 1.85, y: 4.82, w: 1.0, h: 0.3, fontSize: 12, valign: 'middle' });
  s.addShape(pres.shapes.RECTANGLE, { x: 2.9, y: 4.88, w: 0.18, h: 0.18, fill: { color: K.grey }, line: { type: 'none' } });
  T(s, '틀 없음 (비교판)', { x: 3.15, y: 4.82, w: 1.6, h: 0.3, fontSize: 12, valign: 'middle' });
  T(s, bullets(['사람은 틀 없는 판에 P를 더 많이 줬다: 4편 대 7편',
                 '같은 이야기 12쌍 중 9쌍은 사람 판정이 같았다. 틀을 벗기자 P가 된 쌍이 3쌍, 그 반대는 0쌍',
                 '모델별 사람 P: Claude 6/12, GPT 5/12'], { fontSize: 14 }), { x: 6.3, y: 1.5, w: 3.3, h: 3.4 });
  foot(s, '한 쌍의 두 판을 다른 평가자가 봤고 평가자가 2명뿐이라, 이 차이를 틀 탓이라고 단정할 수는 없다');
  s.addNotes('틀이 광고를 낫게 만드는지 보려고 틀만 벗긴 비교판을 만들었다. 어느 판정자로 봐도 틀이 낫다는 근거는 없었고, 사람은 오히려 틀 없는 판에 P를 더 줬다. 다만 평가자 2명이라 단정은 못 한다. (40초)'); }

// 11. 잘된 사례
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '잘된 사례: 「정산 더비」는 사람과 두 판정자가 모두 통과시켰다');
  [['① 일상: 돈 얘기를 못 꺼낸다', '탕비실에서 "태오야 혹시 어제 정산"까지 쳤다가 지우는 하은'],
   ['② 틀: 같은 순간을 축구 중계로', '중계석의 해설위원들 · 말풍선 "슈팅 각도 재다가… 접습니다!" (광고안에서 해설은 목소리로만)'],
   ['③ 광고: 말 대신 링크로 패스', '정산 링크만 보낸 채팅 화면 · 자막 "돈 얘기, 꺼내기 어색할 땐 링크로. 나눠페이"']].forEach(([h, d], i) => {
    const x = 0.5 + i * 3.07;
    slot(s, x, 1.25, 2.86, 1.6, '제미나이 이미지', d);
    T(s, h, { x, y: 2.92, w: 2.86, h: 0.35, fontSize: 13, bold: true }); });
  T(s, [{ text: 'Claude · 정산 앱 브리프 · 스포츠 중계 틀 · 광고안 4장', options: { bold: true, fontSize: 11, color: K.quiet, breakLine: true, paraSpaceAfter: 4 } },
        ...bullets(['저녁값을 독촉하던 하은이 결국 자기도 숙소비를 안 갚은 걸 알게 되고, 경기는 하은의 자책골로 끝난다',
                    '3단 극 고르기에서 못 채운 기준이 하나도 없던 유일한 극'], { fontSize: 12 })],
    { x: 0.5, y: 3.45, w: 5.6, h: 1.6 });
  ['사람', 'Claude', 'GPT'].forEach((h, k) => T(s, h, { x: 7.42 + k * 0.7, y: 3.45, w: 0.6, h: 0.28, fontSize: 10, color: K.quiet, align: 'center' }));
  [['틀 있음', 'P', 'P', 'P'], ['틀 없음', 'P', 'P', 'P']].forEach(([c, a, b, d], i) => { const y = 3.78 + i * 0.42;
    T(s, c, { x: 6.55, y, w: 0.85, h: 0.3, fontSize: 12, bold: true, valign: 'middle' });
    pill(s, 7.44, y, a); pill(s, 8.14, y, b); pill(s, 8.84, y, d); });
  foot(s, '이미지는 광고안 4장을 제미나이로 그린 콘티 예시로, 실험과 평가에는 쓰지 않았다');
  s.addNotes('가장 잘된 사례. 돈 얘기를 못 꺼내고 메시지를 썼다 지우는 평범한 순간을, 축구 중계가 결정적 슈팅을 망설이는 장면처럼 해설한다. 그리고 하은은 말 대신 정산 링크로 패스한다. 이게 광고 메시지다. 이야기 끝에는 독촉하던 하은이 자기도 돈을 안 갚았다는 게 밝혀져 자책골로 끝난다. 두 판 모두 사람과 두 판정자가 통과시켰고, 극 고르기에서 못 채운 기준이 없던 유일한 극이다. (60초)'); }

// 12. 시연
{ const s = pres.addSlide({ masterName: 'DARK' });
  T(s, '라이브 데모', { x: 0.7, y: 0.9, w: 8.6, h: 0.7, fontSize: 30, bold: true, color: 'FFFFFF' });
  T(s, '실험에 쓰지 않은 새 제품으로 3단을 지금 실행한다', { x: 0.7, y: 1.6, w: 8.6, h: 0.5, fontSize: 18, color: 'D0D0D0' });
  [['브리프 입력', '새 제품'], ['이야기 고르기', '약 30초'], ['사람 확인', 'AI가 경고하면'], ['광고안 쓰기', '약 2분'], ['평가', '판정 AI 2종']].forEach(([h, d], i) => {
    const x = 0.7 + i * 1.75;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 2.45, w: 1.55, h: 1.0, rectRadius: 0.08, fill: { color: i === 2 ? K.accent : '333336' }, line: { type: 'none' } });
    T(s, [{ text: h, options: { bold: true, fontSize: 13, color: 'FFFFFF', breakLine: true } }, { text: d, options: { fontSize: 11, color: i === 2 ? 'FFFFFF' : K.grey } }],
      { x, y: 2.5, w: 1.55, h: 0.9, align: 'center', valign: 'middle' }); });
  T(s, bullets(['일상 이야기 12편과 틀 씌운 판(1·2단)은 원래 설계대로 브리프 전에 미리 만들어 둔 본 실험 결과를 쓴다',
                 '모델은 이 노트북의 Claude Code와 Codex를 직접 실행한다. 실행 기록은 demo/live/runs/에 남는다'], { fontSize: 13, color: 'FFFFFF' }),
    { x: 0.7, y: 3.8, w: 8.6, h: 1.1 });
  T(s, 'demo/live/start.command · 인터넷이 안 되면 기록 재생 화면(demo/index.html)', { x: 0.7, y: 4.95, w: 8.6, h: 0.35, fontSize: 11, color: K.grey });
  s.addNotes('[라이브 데모 3분 이상] demo/live/start.command 실행 → 브라우저. 예시 브리프(한밤면 컵라면 또는 톡시원 탄산수)를 고르거나 청중에게 제품을 받아 입력 → "AI에게 맡기기". 이야기 고르기(약 30초): 12편 중 하나가 골라지고 세 기준 판단이 뜬다. 경고가 있으면 주황 상자에서 사람이 "진행"을 눌러야 넘어간다: 이게 우리가 찾은 사람 확인 지점. 광고안(약 2분): 기다리는 동안 원래 이야기와 틀을 설명. 장면 카드가 뜨면 한두 장면 읽기. 평가: Claude와 GPT 판정이 다르게 나올 수 있다: 판정자끼리 갈린다는 결과와 연결. 멈추면 기록 재생 화면으로 전환.'); }

// 13. 문제 단계
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '사람이 짚은 문제는 대부분 한 단계로 거슬러 올라간다');
  [['2', '1단 일상극', '이야기 논리가 맞지 않음', '인과, 계산, 행동 동기가 앞뒤가 안 맞는다'],
   ['3', '2단 틀 씌우기', '틀과 이야기가 어긋남', '왜 이 틀인지 드러나지 않는다. 세 편 모두 틀 없는 판은 P'],
   ['7', '3단 광고로 바꾸기', '광고가 부자연스러움', '제품이 이야기에 억지로 끼워지거나, 이야기와 광고 메시지가 안 이어진다']].forEach(([n, st, h, d], i) => {
    const x = 0.5 + i * 3.07, hl = i === 2;
    box(s, x, 1.35, 2.86, 3.4, hl ? K.accentBg : 'FFFFFF', hl ? K.accent : K.line);
    T(s, st, { x: x + 0.25, y: 1.55, w: 2.4, h: 0.35, fontSize: 12, bold: true, color: K.quiet });
    T(s, n + '편', { x: x + 0.25, y: 1.9, w: 2.4, h: 0.9, fontSize: 40, bold: true, color: hl ? K.accent : K.ink });
    T(s, h, { x: x + 0.25, y: 2.85, w: 2.4, h: 0.45, fontSize: 15, bold: true });
    T(s, d, { x: x + 0.25, y: 3.32, w: 2.4, h: 1.3, fontSize: 12, color: K.quiet }); });
  foot(s, '사람 NP 이유를 읽고 문제가 처음 나타난 파일을 찾았다. 한 편에 유형이 겹치기도 한다. 3단 7편 중 6편은 제품 자리를 3단에서 새로 만든 극');
  s.addNotes('사람이 NP를 준 이유를 하나씩 읽고, 그 문제가 처음 나타난 파일을 찾았다. 대부분 한 단계로 거슬러 올라갔다. 가장 많은 건 3단의 광고 부자연, 7편이고 그중 6편은 제품 자리를 3단에서 새로 만든 극이었다. (45초)'); }

// 14. 사람 확인 지점
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '사람 확인 지점은 문제가 생기는 세 단계 바로 뒤에 둔다');
  s.addImage({ path: path.join(root, 'docs', 'figures', 'human_checkpoints.png'), x: 0.4, y: 1.35, w: 6.0, h: 6.0 * 632 / 1344 });
  T(s, [{ text: '판정 에이전트로 대신하지 않은 이유', options: { bold: true, fontSize: 14, breakLine: true, paraSpaceAfter: 6 } },
        ...bullets(['Claude 판정자는 사람이 NP를 준 7편을 통과시켰다', 'GPT 판정자는 사람이 P를 준 7편을 떨어뜨렸다',
                    '판정자끼리 11/24만 같다. 누구를 붙이냐에 따라 고치는 방향이 바뀐다'], { fontSize: 12 })],
    { x: 6.65, y: 1.4, w: 2.95, h: 3.6 });
  foot(s, '확인 지점을 넣고 다시 돌려 본 것은 아니다. 결과에서 원인을 거꾸로 추적해 넣을 지점을 식별했다');
  s.addNotes('그래서 사람이 확인할 지점은 세 곳이면 된다. 1단 뒤에 이야기 논리, 2단 뒤에 틀과 이야기의 어울림, 극 고르기 뒤에 에이전트가 적은 못 채운 기준. 판정 에이전트를 생성 루프에 넣어 자동으로 고치게 하지 않은 이유는, 지금 판정자가 사람과 맞지 않고 판정자끼리도 다르기 때문이다. (60초)'); }

// 15. 번외
{ const s = pres.addSlide({ masterName: 'LIGHT' });
  title(s, '번외: 1단과 3단을 합치자 광고 연결 지적은 사라졌지만 새 문제가 생겼다');
  const col = (x, head, sub, big, bigLabel, lines, hl) => {
    box(s, x, 1.35, 4.4, 3.4, hl ? K.accentBg : 'FFFFFF', hl ? K.accent : K.line);
    T(s, [{ text: head, options: { bold: true, fontSize: 15, breakLine: true } }, { text: sub, options: { fontSize: 11, color: K.quiet } }], { x: x + 0.25, y: 1.5, w: 3.9, h: 0.65 });
    T(s, big, { x: x + 0.25, y: 2.2, w: 3.9, h: 0.75, fontSize: 32, bold: true, color: hl ? K.accent : K.ink });
    T(s, bigLabel, { x: x + 0.25, y: 2.95, w: 3.9, h: 0.3, fontSize: 11, color: K.quiet });
    T(s, bullets(lines, { fontSize: 12 }), { x: x + 0.25, y: 3.35, w: 3.95, h: 1.35 }); };
  col(0.5, '본 실험 (3단계)', '브리프 없이 쓴 극을 고른 뒤 제품을 넣음', '2/6', '사람 P (Claude 틀 있음, 평가자 1명)',
      ['가장 많은 지적: "광고와 이야기가 안 이어진다"', '제품 자리를 3단에서 새로 만듦'], false);
  col(5.1, '번외 M (1단+3단)', '브리프를 알고 일상극을 씀, 같은 틀', '8/12', '사람 판정 P (평가자 2명 × 6편), 둘 다 P 3편',
      ['광고 연결 지적 0건', '새 지적: 제품이 나쁘게 보임 (식어 버린 캔커피, 하루 묵힌 도시락)'], true);
  foot(s, '같은 평가자의 두 번째 평가라 형식을 이미 알았다. 6편씩이라 사례 수준');
  s.addNotes('가장 많던 광고 부자연 문제를 겨냥해, 브리프를 알고 일상극을 쓰게 해 봤다. 광고 연결 지적은 사라졌지만, 제품이 사건의 일부가 되면서 식은 커피처럼 제품이 나쁘게 보이는 문제가 새로 나왔다. 단계를 합치면 문제가 없어지는 게 아니라 옮겨 간다. (45초)'); }

// 16. 결론
{ const s = pres.addSlide({ masterName: 'DARK' });
  T(s, '에이전트는 쓸 만한 광고안을 낼 수 있지만,\n세 지점에서는 아직 사람이 봐야 한다', { x: 0.7, y: 0.8, w: 8.6, h: 1.3, fontSize: 26, bold: true, color: 'FFFFFF' });
  T(s, bullets(['사람 개입 없이 24편 중 11편이 통과했다',
                 '문제는 대부분 일상극, 틀, 광고화 중 한 단계로 거슬러 올라갔다',
                 '판정 에이전트는 사람과 맞는 정도가 낮아 아직 확인 지점을 대신할 수 없다'], { fontSize: 15, color: 'FFFFFF' }),
    { x: 0.7, y: 2.35, w: 8.6, h: 1.6 });
  T(s, '한계: 광고안 24편, 평가자 2명, 장면 글로만 평가, 원인 단계는 한 명이 추적', { x: 0.7, y: 4.05, w: 8.6, h: 0.4, fontSize: 12, color: K.grey });
  T(s, '질문 받겠습니다', { x: 0.7, y: 4.6, w: 8.6, h: 0.5, fontSize: 18, bold: true, color: K.accent });
  s.addNotes('정리. 사람 개입 없이도 절반 가까이 통과했고, 문제는 한 단계로 짚을 수 있었다. 그래서 세 지점에서 사람이 확인하면 나머지는 자동으로 돌릴 수 있다. 한계와 함께 마무리하고 질문 받겠습니다. (40초)'); }

pres.writeFile({ fileName: out }).then(f => console.log('wrote', f));
