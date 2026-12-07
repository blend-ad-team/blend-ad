"""라이브 데모 서버: 브라우저에서 브리프를 넣으면 3단(극 고르기 → 광고안)과 판정을 실제로 실행한다.
Usage: python3 demo/live/server.py   → http://localhost:8765
- 1·2단(라이브러리)은 run 07 Claude 결과를 쓴다(원래 설계도 브리프 전에 미리 만든다). setup_ws.py가 demo/live/ws를 만든다.
- 모델: Claude(Claude Code CLI `claude -p --model claude-opus-5-5`, 읽기 도구만) 또는 GPT(Codex CLI `codex exec`, 읽기 전용). API 키 없이 로그인된 계정으로 돈다.
- 실행마다 입력·출력·로그를 demo/live/runs/<시각>/ 에 남긴다.
"""
import http.server, json, os, re, subprocess, threading, time, uuid, html
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.join(HERE, 'ws')
RUNS = os.path.join(HERE, 'runs')
PORT = int(os.environ.get('PORT', '8765'))
JOBS = {}
TIMEOUT = 600

def tpl(name, **kw):
    t = open(os.path.join(HERE, 'prompts', name), encoding='utf-8').read()
    for k, v in kw.items(): t = t.replace('{' + k + '}', v)
    assert not re.search(r'\{(WS|BRIEF|X|SELECTION|SCENES|AD)\}', t), name
    return t

def run_model(model, prompt, rundir, tag):
    open(os.path.join(rundir, tag + '.prompt.txt'), 'w', encoding='utf-8').write(prompt)
    if model == 'gpt':
        outf = os.path.join(rundir, tag + '.out.txt')
        cmd = ['codex', 'exec', '-C', WS, '-s', 'read-only', '--skip-git-repo-check', '-m', 'gpt-6-astra', '-o', outf, '-']
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=TIMEOUT)
        out = open(outf, encoding='utf-8').read() if os.path.exists(outf) else ''
    else:
        cmd = ['claude', '-p', '--model', 'claude-opus-5-5', '--tools', 'Read', '--allowedTools', 'Read', '--strict-mcp-config',
               '--setting-sources', '', '--no-session-persistence', '--output-format', 'text']
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=TIMEOUT, cwd=WS)
        out = p.stdout
        open(os.path.join(rundir, tag + '.out.txt'), 'w', encoding='utf-8').write(out)
    open(os.path.join(rundir, tag + '.log'), 'w', encoding='utf-8').write(
        ' '.join(cmd) + f'\n\nexit={p.returncode}\n\n--- stderr ---\n' + (p.stderr or '')[-4000:])
    if p.returncode != 0 or not out.strip():
        raise RuntimeError(f'{model} 실행 실패 (exit {p.returncode}): ' + (p.stderr or '')[-300:])
    return out, ' '.join(cmd[:4]) + ' …'

def section(t, pat):
    m = re.search(r'^## ' + pat + r'[^\n]*\n(.*?)(?=^## |\Z)', t, re.S | re.M)
    return m.group(1).strip() if m else ''

def do_select(job):
    a = job['args']; rundir = job['rundir']
    open(os.path.join(rundir, 'brief.md'), 'w', encoding='utf-8').write(a['brief'])
    bname = os.path.basename(rundir) + '.md'
    open(os.path.join(WS, 'briefs', bname), 'w', encoding='utf-8').write(a['brief'])
    out, cmd = run_model(a['model'], tpl('select.md', WS=WS, BRIEF=bname), rundir, 'select')
    m = re.search(r'\{.*\}', out, re.S)
    sel = json.loads(m.group(0))
    assert re.fullmatch(r'[A-L]', sel['letter']), sel
    json.dump(sel, open(os.path.join(rundir, 'select.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return {'sel': sel, 'brief_file': bname, 'cmd': cmd}

def do_ad(job):
    a = job['args']; rundir = job['rundir']
    sel = a['sel']
    seltext = '\n'.join([f"- 고른 극: S2_{sel['letter']}", f"- 관객 상황: {sel['audience']}", f"- 제품 자리: {sel['product']}",
                         f"- 결말 방향: {sel['ending']}", f"- 제품이 놓일 자리: {sel['product_spot']}", f"- 못 채운 기준: {sel['unmet']}"])
    out, cmd = run_model(a['model'], tpl('ad.md', WS=WS, BRIEF=a['brief_file'], X=sel['letter'], SELECTION=seltext), rundir, 'ad')
    out = out[out.find('# '):] if '# ' in out else out
    open(os.path.join(rundir, 'ad.md'), 'w', encoding='utf-8').write(out)
    title = out.splitlines()[0].lstrip('# ').strip()
    sc = section(out, '장면 단위 기술')
    scenes = []
    for para in re.split(r'\n(?=\s*(?:\*\*)?\d{1,2}[\.장])', sc):
        para = para.strip()
        if not para: continue
        m = re.match(r'(?:\*\*)?(\d{1,2})[\.장]\s*(?:\*\*)?\s*(\[[^\]]*\])?\s*(\([^)]*\))?\s*(.*)', para, re.S)
        if m: scenes.append({'n': m.group(1), 'place': (m.group(2) or '').strip('[]'), 'time': (m.group(3) or '').strip('()'), 'text': re.sub(r'\s+', ' ', m.group(4)).strip()})
    open(os.path.join(rundir, 'scenes.md'), 'w', encoding='utf-8').write('# 장면 요약\n\n' + sc + '\n')
    return {'title': title, 'concept': re.sub(r'\s+', ' ', section(out, '전체 컨셉')), 'scenes': scenes, 'cmd': cmd}

def do_judge(job):
    a = job['args']; rundir = job['rundir']
    # 판정자는 브리프·선택 기록 없이 장면 파일만 본다: 작업 폴더 안의 별도 파일로 둔다
    scen = os.path.join(WS, 'judge_' + os.path.basename(rundir) + '.md')
    open(scen, 'w', encoding='utf-8').write(open(os.path.join(rundir, 'scenes.md'), encoding='utf-8').read())
    out, cmd = run_model(a['judge_model'], tpl('judge.md', SCENES=scen), rundir, 'judge_' + a['judge_model'])
    v = re.search(r'판정:\s*(NP|P)', out); r = re.search(r'이유:\s*(.+)', out)
    return {'verdict': v.group(1) if v else '?', 'reason': (r.group(1) if r else out[:300]).replace('```', '').strip(), 'cmd': cmd, 'model': a['judge_model']}

def do_storyboard(job):
    # 부가 기능(파이프라인 밖, 평가하지 않음): 광고안 장면마다 제미나이용 이미지 프롬프트
    a = job['args']; rundir = job['rundir']
    adf = os.path.join(WS, 'story_' + os.path.basename(rundir) + '.md')
    open(adf, 'w', encoding='utf-8').write(open(os.path.join(rundir, 'ad.md'), encoding='utf-8').read())
    out, cmd = run_model(a['model'], tpl('storyboard.md', WS=WS, AD=adf, X=a['x']), rundir, 'storyboard')
    sb = json.loads(re.search(r'\{.*\}', out, re.S).group(0))
    json.dump(sb, open(os.path.join(rundir, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return {'sb': sb, 'cmd': cmd}

STEPS = {'select': do_select, 'ad': do_ad, 'judge': do_judge, 'storyboard': do_storyboard}

def worker(jid):
    job = JOBS[jid]
    try:
        job['result'] = STEPS[job['step']](job); job['status'] = 'done'
    except Exception as e:
        job['status'] = 'error'; job['error'] = str(e)
    job['end'] = time.time()

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype='application/json; charset=utf-8'):
        b = body if isinstance(body, bytes) else body.encode('utf-8')
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path in ('/', '/index.html'):
            return self.send(200, open(os.path.join(HERE, 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
        if self.path == '/replay':
            return self.send(200, open(os.path.join(os.path.dirname(HERE), 'index.html'), 'rb').read(), 'text/html; charset=utf-8')
        if self.path == '/library.json':
            return self.send(200, open(os.path.join(HERE, 'library.json'), 'rb').read())
        if self.path.startswith('/api/job/'):
            j = JOBS.get(self.path.rsplit('/', 1)[1])
            if not j: return self.send(404, '{}')
            end = j.get('end') or time.time()
            return self.send(200, json.dumps({'status': j['status'], 'elapsed': round(end - j['start'], 1), 'result': j.get('result'),
                                              'error': j.get('error'), 'run': os.path.relpath(j['rundir'], os.path.dirname(os.path.dirname(HERE)))}, ensure_ascii=False))
        self.send(404, '{}')
    def do_POST(self):
        if self.path != '/api/start': return self.send(404, '{}')
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])).decode('utf-8'))
        step = body['step']
        if step not in STEPS: return self.send(400, '{}')
        rundir = body.get('rundir') or os.path.join(RUNS, time.strftime('%Y%m%d-%H%M%S'))
        os.makedirs(rundir, exist_ok=True)
        jid = uuid.uuid4().hex[:10]
        JOBS[jid] = {'step': step, 'args': body, 'rundir': rundir, 'status': 'running', 'start': time.time()}
        threading.Thread(target=worker, args=(jid,), daemon=True).start()
        self.send(200, json.dumps({'job': jid, 'rundir': rundir}))

if __name__ == '__main__':
    if not os.path.isdir(WS): raise SystemExit('먼저 python3 demo/live/setup_ws.py . 를 실행하세요')
    os.makedirs(RUNS, exist_ok=True)
    print(f'라이브 데모: http://localhost:{PORT}')
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
