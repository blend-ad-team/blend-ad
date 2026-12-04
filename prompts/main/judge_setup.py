"""4단 추가 판정자(GPT·Gemini) 준비: 광고안마다 따로 떨어진 작업 폴더를 만든다.
Usage: python3 judge_setup.py <repo_root> <work_root>
출력: <work_root>/<V###>/scene.md (4단과 같은 장면 파일), <work_root>/<V###>/prompt.txt
prompt.txt = prompts/judge_pnp.md 그대로, {SCENES} 자리에 scene.md. 폴더에는 이 두 파일만 둔다.
"""
import os, sys, shutil
root, work = sys.argv[1], sys.argv[2]
sc = os.path.join(root, 'runs', '07_eval', 'scenes')
tpl = open(os.path.join(root, 'prompts', 'judge_pnp.md'), encoding='utf-8').read()
assert '{SCENES}' in tpl
codes = sorted(f[:-3] for f in os.listdir(sc) if f.endswith('.md'))
for c in codes:
    d = os.path.join(work, c); os.makedirs(d, exist_ok=True)
    shutil.copy(os.path.join(sc, c + '.md'), os.path.join(d, 'scene.md'))
    open(os.path.join(d, 'prompt.txt'), 'w', encoding='utf-8').write(tpl.replace('{SCENES}', 'scene.md'))
print(len(codes), 'folders'); print(' '.join(codes))
