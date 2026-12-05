"""5단 평가지 HTML: runs/07_eval/human/평가자N.md → runs/07_eval/human/html/평가자N.html
Usage: python3 make_human_html.py <repo_root> [human_dir] [tag]
  human_dir 기본 runs/07_eval/human, tag(번외 등)는 저장 키와 답 파일 이름에 붙는다 — 이전 평가지 답과 섞이지 않게.
내용(안내·질문·장면)은 md 평가지와 같다. 대응표는 넣지 않는다.
평가자가 P/NP를 누르고 NP면 이유를 적는다. 답은 브라우저에 자동 저장된다.
'답 저장'을 누르면 답이 박힌 HTML(평가자N_답.html)이 내려받아진다 → 그 파일을 돌려받아 읽는다.
돌려받은 파일 안의 <script id="answers" type="application/json"> 에 답이 들어 있다.
"""
import os, re, sys, html, json
root = sys.argv[1]
hd = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(root, 'runs', '07_eval', 'human')
TAG = sys.argv[3] if len(sys.argv) > 3 else ''
od = os.path.join(hd, 'html'); os.makedirs(od, exist_ok=True)

def inline(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s))
def body_html(md):
    out = []
    for blk in re.split(r'\n\s*\n', md.strip()):
        lines = [l for l in blk.splitlines() if l.strip()]
        if not lines: continue
        if lines[0].startswith('#'):
            out.append('<h4>' + inline(lines[0].lstrip('#').strip()) + '</h4>'); lines = lines[1:]
        if lines: out.append('<p>' + '<br>'.join(inline(l) for l in lines) + '</p>')
    return '\n'.join(out)

CSS = '''
*{box-sizing:border-box}
body{font-family:"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;font-size:16px;line-height:1.75;color:#1a1a1a;background:#f3f3f1;margin:0}
main{max-width:760px;margin:0 auto;padding:24px 18px 120px}
h1{font-size:24px;margin:8px 0 12px}
.card{background:#fff;border:1px solid #ddd;border-radius:10px;padding:20px 22px;margin:0 0 22px}
.q{background:#fafaf6;border-left:4px solid #555;padding:12px 14px;margin:12px 0}
.ad h2{font-size:20px;margin:0 0 12px;padding-bottom:8px;border-bottom:2px solid #222}
.ad h4{margin:14px 0 4px} .ad p{margin:0 0 10px}
.ans{margin-top:16px;padding:14px;border-radius:8px;background:#f6f6f6;border:1px solid #ccc}
.ans.done{background:#eef6ee;border-color:#7a7}
.btn{font:inherit;font-weight:bold;padding:8px 22px;margin-right:8px;border:2px solid #333;border-radius:8px;background:#fff;cursor:pointer}
.btn.on{background:#222;color:#fff}
textarea{width:100%;font:inherit;font-size:15px;margin-top:10px;padding:8px;border:1px solid #aaa;border-radius:6px;min-height:52px}
.hint{font-size:13px;color:#a33;margin-top:6px}
#bar{position:fixed;left:0;right:0;bottom:0;background:#222;color:#fff;padding:12px 18px;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}
#bar button{font:inherit;padding:8px 18px;border-radius:8px;border:0;cursor:pointer;font-weight:bold}
#save{background:#4c9;color:#000} #copy{background:#ddd}
#bar button:disabled{background:#666;color:#aaa;cursor:not-allowed}
#msg{font-size:14px}
'''

JS = r'''
const NAME = document.body.dataset.name, TAG = document.body.dataset.tag, KEY = 'blend-human-' + NAME + TAG;
const CODES = [...document.querySelectorAll('.ad')].map(e => e.dataset.code);
let A = {};
try { A = JSON.parse(document.getElementById('answers').textContent) || {}; } catch (e) { A = {}; }
if (!Object.keys(A).length) { try { A = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { A = {}; } }
function store() { try { localStorage.setItem(KEY, JSON.stringify(A)); } catch (e) {} render(); }
function render() {
  let n = 0;
  for (const c of CODES) {
    const a = A[c] || {}, box = document.querySelector(`.ad[data-code="${c}"] .ans`);
    box.querySelectorAll('.btn').forEach(b => b.classList.toggle('on', b.dataset.v === a.v));
    const ta = box.querySelector('textarea');
    if (document.activeElement !== ta) ta.value = a.r || '';
    const ok = a.v === 'P' || (a.v === 'NP' && (a.r || '').trim());
    box.classList.toggle('done', !!ok);
    box.querySelector('.hint').textContent = a.v === 'NP' && !(a.r || '').trim() ? 'NP면 이유를 한 줄 적어 주세요.' : '';
    if (ok) n++;
  }
  document.getElementById('prog').textContent = `${n} / ${CODES.length} 답함`;
  document.getElementById('save').disabled = n < CODES.length;
  document.getElementById('copy').disabled = n < CODES.length;
}
document.querySelectorAll('.ad').forEach(ad => {
  const c = ad.dataset.code;
  ad.querySelectorAll('.btn').forEach(b => b.onclick = () => { A[c] = Object.assign(A[c] || {}, { v: b.dataset.v }); store(); });
  ad.querySelector('textarea').oninput = e => { A[c] = Object.assign(A[c] || {}, { r: e.target.value }); store(); };
});
function asText() {
  return CODES.map(c => `${c}: ${A[c].v}` + (A[c].v === 'NP' ? ` — ${A[c].r.trim().replace(/\s+/g, ' ')}` : (A[c].r || '').trim() ? ` — ${A[c].r.trim().replace(/\s+/g, ' ')}` : '')).join('\n');
}
document.getElementById('save').onclick = () => {
  const doc = document.documentElement.cloneNode(true);
  doc.querySelector('#answers').textContent = JSON.stringify(A);
  doc.querySelector('#plain').textContent = asText();
  const blob = new Blob(['<!DOCTYPE html>\n' + doc.outerHTML], { type: 'text/html' });
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = NAME + (TAG ? '_' + TAG : '') + '_답.html'; a.click();
  document.getElementById('msg').textContent = `${NAME}${TAG ? '_' + TAG : ''}_답.html 파일이 내려받아졌어요. 이 파일을 보내 주세요.`;
};
document.getElementById('copy').onclick = () => {
  navigator.clipboard.writeText(asText()).then(() => document.getElementById('msg').textContent = '답을 복사했어요.',
    () => document.getElementById('msg').textContent = '복사가 안 됐어요. "답 저장"을 써 주세요.');
};
render();
'''

for name in ['평가자1', '평가자2']:
    t = open(os.path.join(hd, name + '.md'), encoding='utf-8').read()
    q = re.search(r'\*\*P / NP\*\*: (.+)', t).group(1)
    ads = re.findall(r'^## (\d+)\. ([A-Z]\d+)\n(.*?)(?=^---$|\Z)', t, re.S | re.M)
    N = len(ads); assert N >= 1, name
    h = [f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         f'<title>평가지{" " + TAG if TAG else ""} ({name})</title><style>{CSS}</style></head><body data-name="{name}" data-tag="{TAG}"><main>',
         '<div class="card">', f'<h1>평가지{" " + TAG if TAG else ""} ({name})</h1>',
         f'<p>아래는 유튜브 스케치 영상 {N}편의 장면 요약입니다. 의도나 배경은 알려드리지 않습니다. 한 편씩 읽고, 편마다 하나만 답해 주세요.</p>',
         f'<div class="q"><b>P / NP</b>: {inline(q)}</div>',
         '<p>NP면 (1)(2)(3) 중 어디서 걸렸는지와 장면 번호를 한 줄로 적어 주세요. 앞 편으로 돌아가 답을 고치지 말아 주세요.</p>',
         f'<p>답은 이 브라우저에 자동으로 저장됩니다. {N}편을 다 답하면 아래 <b>답 저장</b> 버튼으로 파일을 받아 보내 주세요.</p>',
         '</div>']
    for i, code, body in ads:
        h += [f'<section class="card ad" data-code="{code}"><h2>{i}. {code}</h2>', body_html(body),
              '<div class="ans"><b>답:</b> <button class="btn" data-v="P">P</button><button class="btn" data-v="NP">NP</button>',
              '<textarea placeholder="NP면 이유 한 줄 (예: (3) 5장면 — …)"></textarea><div class="hint"></div></div></section>']
    h += ['</main>',
          '<div id="bar"><span id="prog"></span><button id="save" disabled>답 저장</button><button id="copy" disabled>답 복사</button><span id="msg"></span></div>',
          '<script id="answers" type="application/json">{}</script>',
          '<script id="plain" type="text/plain"></script>',
          f'<script>{JS}</script></body></html>']
    open(os.path.join(od, name + (f'_{TAG}' if TAG else '') + '.html'), 'w', encoding='utf-8').write('\n'.join(h))
    print(name, len(ads), 'ads')
