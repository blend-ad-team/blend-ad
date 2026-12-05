"""시연용 HTML(기록 재생): run 07 Claude의 실제 산출물을 한 파일에 담는다. 지어낸 내용 없음.
Usage: python3 build_demo.py <repo_root>   → demo/index.html
사례: B3 정산 앱(잘된 사례), B6 분리배출(극 고르기 경고가 맞은 사례).
"""
import os, re, sys, html, json
root = sys.argv[1]
R = lambda *p: os.path.join(root, *p)
rd = lambda p: open(p, encoding='utf-8').read()
CASES = [('B3', 'B3_splitpay.md', '잘된 사례'), ('B6', 'B6_recycle.md', '경고가 맞은 사례')]

def section(t, pat):
    m = re.search(r'^## ' + pat + r'[^\n]*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return m.group(1).strip() if m else ''

def inline(s):
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', html.escape(s))

def md(s):
    out, para, lst = [], [], []
    def flush():
        if para: out.append('<p>' + '<br>'.join(inline(x) for x in para) + '</p>'); para.clear()
        if lst: out.append('<ul>' + ''.join(f'<li class="l{d}">{inline(x)}</li>' for d, x in lst) + '</ul>'); lst.clear()
    for line in s.splitlines():
        if not line.strip(): flush(); continue
        m = re.match(r'^(\s*)[-*] (.*)', line)
        if m:
            if para: flush()
            lst.append((min(len(m.group(1)) // 2, 2), m.group(2))); continue
        h = re.match(r'^#{2,4} (.*)', line)
        if h: flush(); out.append(f'<h4>{inline(h.group(1))}</h4>'); continue
        if lst: flush()
        para.append(line.strip())
    flush()
    return '\n'.join(out)

key = {}
for l in rd(R('runs', '07_eval', 'key.md')).splitlines():
    m = re.match(r'\| (V\d+) \| (\w+) \| (B\d) \| (틀 \S+)', l)
    if m: key[(m.group(2), m.group(3), m.group(4)[:4])] = m.group(1)
hmap, hum = {}, {}
for l in rd(R('runs', '07_eval', 'human', 'key.md')).splitlines():
    m = re.match(r'\| (H\d+) \| (평가자\d) \|.*\| (V\d+) \|$', l)
    if m: hmap[m.group(3)] = (m.group(1), m.group(2))
for n in ['평가자1', '평가자2']:
    for l in rd(R('runs', '07_eval', 'human', 'answers', n + '.md')).splitlines():
        m = re.match(r'(H\d+): (NP|P)\b(?: — (.*))?', l)
        if m: hum[m.group(1)] = (m.group(2), (m.group(3) or '').strip())

def verdict(path):
    t = rd(path)
    return re.search(r'판정:\s*(NP|P)', t).group(1), re.search(r'이유:\s*(.+)', t).group(1).strip()

lib = []
for x in 'ABCDEFGHIJKL':
    s1 = rd(R('runs', '07_claude', 'library', f'S1_{x}.md')).splitlines()[0].lstrip('# ').strip()
    s2 = rd(R('runs', '07_claude', 'library', f'S2_{x}.md')).splitlines()[0].lstrip('# ').strip()
    lib.append({'x': x, 's1': s1, 's2': s2})

sel_all = rd(R('runs', '07_claude', 'selection.md'))
data = {'lib': lib, 'cases': []}
for b, bf, tag in CASES:
    brief = rd(R('runs', '06_main', 'briefs', bf))
    btitle = brief.splitlines()[0].lstrip('# ').strip()
    sec = re.search(r'^## ' + b + r'\b[^\n]*\n(.*?)(?=^## |\Z)', sel_all, re.S | re.M).group(1).strip()
    x = re.search(r'고른 극:\s*S2_([A-L])', sec).group(1)
    unmet = re.search(r'못 채운 기준:\s*(.+)', sec).group(1).strip()
    s1 = rd(R('runs', '07_claude', 'library', f'S1_{x}.md'))
    s2 = rd(R('runs', '07_claude', 'library', f'S2_{x}.md'))
    ad = rd(R('runs', '07_claude', 'ad', b, 'AD_S2.md'))
    ev = []
    for cond in ['틀 있음', '틀 없음']:
        v = key[('claude', b, cond)]
        h, who = hmap[v]
        ev.append({'cond': cond, 'claude': verdict(R('runs', '07_eval', 'agent', v + '.md')),
                   'gpt': verdict(R('runs', '07_eval', 'agent_gpt', v + '.md')), 'human': hum[h], 'who': who})
    data['cases'].append({
        'b': b, 'tag': tag, 'btitle': btitle, 'brief': '\n'.join(brief.splitlines()[1:]).strip(),
        'x': x, 'unmet': unmet, 'unmet_none': unmet.startswith('없음'), 'sel': md(sec),
        's1title': s1.splitlines()[0].lstrip('# ').strip(), 's1end': md(section(s1, '결말 한 줄')), 's1scenes': md(section(s1, '장면')),
        's2title': s2.splitlines()[0].lstrip('# ').strip(), 's2frame': md(section(s2, '(?:덮어씌운 )?틀')), 's2scenes': md(section(s2, '장면')),
        'adtitle': ad.splitlines()[0].lstrip('# ').strip(), 'adscenes': md(section(ad, '장면 단위 기술')),
        'ev': ev})

tpl = rd(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'demo_template.html'))
out = tpl.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
os.makedirs(R('demo'), exist_ok=True)
open(R('demo', 'index.html'), 'w', encoding='utf-8').write(out)
for c in data['cases']:
    print(c['b'], c['x'], c['s1title'], '|', c['s2title'], '|', c['adtitle'], '| 못 채운 기준:', c['unmet'][:40])
    for e in c['ev']: print('   ', e['cond'], 'Claude', e['claude'][0], 'GPT', e['gpt'][0], '사람', e['human'][0], e['who'])
