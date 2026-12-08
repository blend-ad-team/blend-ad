# 개념적 혼성으로 만드는 AI 브랜드 스토리와 광고

**일상극에 틀을 덮어씌운 광고 기획: 3단계 에이전트 파이프라인과 사람 개입 지점**

유튜브 스케치 채널 '띱'의 영상 중 평범한 일상 상황 위에 다른 형식·세계·역할(틀)을 덮어씌운 7편을 분석해 스킬로 만들고, 그 스킬을 쓰는 에이전트 세 단계로 광고 기획안을 만든다.

```
1단 일상극 쓰기  →  2단 틀 덮어씌우기  →  [라이브러리]
                                              ↓
                       브리프  →  3단 극 고르기(못 채운 기준 기록) → 광고안 쓰기  →  판정 에이전트 평가  →  사람 평가
```
시험 가동(01~05)에서는 사람이 중간에 극을 고르고 고쳤고, 본 실험(07)은 생성 중 사람 개입 없이 돌렸다.

## 리뷰어 안내
| 보고 싶은 것 | 위치 |
|---|---|
| 결과보고서 | [`docs/report.pdf`](docs/report.pdf) (제출본, 9쪽) · [`docs/report.md`](docs/report.md) |
| 문제 | 보고서 1~2장 |
| AI 활용 | 보고서 3·5장, 스킬 [`skills/`](skills/), 프롬프트 [`prompts/`](prompts/) (보고서 부록에 위치표), 발표 데모 [`demo/storyboard/`](demo/storyboard/), 실행형 데모 [`demo/live/`](demo/live/) |
| 검증 | 보고서 6·7장, 판정 비교 [`runs/07_eval/judges.md`](runs/07_eval/judges.md), 일치도 [`runs/07_eval/agreement.md`](runs/07_eval/agreement.md), 사람 답 [`runs/07_eval/human/answers/`](runs/07_eval/human/answers/), 문제 단계 [`docs/stage_attribution.md`](docs/stage_attribution.md) |
| 개선 | 보고서 4·8장, 문제 → 원인 → 고친 것 → 결과 [`docs/improvements.md`](docs/improvements.md), 번외 실험 [`runs/extra_m_claude/`](runs/extra_m_claude/) |
| 판단 기록 | [`runs/07_decisions.md`](runs/07_decisions.md), [`runs/06_main/decisions.md`](runs/06_main/decisions.md)(폐기 이유), [`runs/05_main/decisions.md`](runs/05_main/decisions.md)(파일럿) |

### 쓴 모델
| 역할 | 모델 | 실행 방식 |
|---|---|---|
| Claude 생성·판정 | claude-opus-5-5 | Claude Code 서브에이전트 |
| GPT 생성·판정 | gpt-6-astra (reasoning effort medium) | Codex CLI 0.168.0 |
| Gemini 판정 (3편에서 중단) | gemini-3.8-flash | Gemini CLI, API 키 |

### 발표 데모
[`demo/storyboard/index.html`](demo/storyboard/index.html)을 브라우저로 연다(서버·인터넷 불필요). 본 실험(run 07) 기록을 실제 파이프라인 순서대로 재생하는 화면이다. 시작 화면에서 모델을 고르고, 브리프 없이 ① 일상극 → ② 컨셉 입히기로 만든 예 한 편과 그렇게 미리 쌓아 둔 이야기 창고(24편, 카드를 누르면 원문)를 본다. 그다음 브리프가 오면 미리 써 둔 브리프를 입력란 6칸에 붙여넣고 → ② 극 고르기(창고 24편 중 고른 극 강조) → 광고안(.md 원문을 문서로 표시) → ③ 검증 → 참고: 콘티 순서로 → 키로 넘긴다. 검증 화면에서는 사람 평가를 입력하면(또는 '실험 기록 불러오기') Claude·GPT 판정과 나란히 보여 준다. 사례는 둘이다: claude를 고르면 B3 「정산 더비 — 말 대신 링크」(기본), gpt를 고르면 B4 「혼자 들려던 명은 거둔다」(백업). 둘 다 사람·Claude·GPT 판정이 모두 P인 컨셉 있는 광고안이다. 브리프·일상극·극 고르기·광고안·판정 이유·사람 평가 기록은 run 07 파일에서 그대로 읽는다. 콘티(B3만, 맨 끝)는 실제 광고안(8장면)을 발표용으로 줄인 참고 자료이고(화면에 표시), 그림은 제미나이로 그렸으며 실험·평가에는 쓰지 않았다. 다시 만들기: `python3 prompts/demo/build_storyboard.py`.

### 실행형 데모
새 브리프를 넣으면 3단(극 고르기 → 광고안)과 판정을 실제로 실행한다. 1·2단 라이브러리는 본 실험 결과를 쓴다.
1. 필요한 것: macOS, Python 3, 로그인된 [Claude Code](https://claude.com/claude-code) CLI (`claude`). GPT를 쓰려면 Codex CLI (`codex`)도 로그인.
2. `demo/live/start.command`를 더블클릭하거나, 저장소 위치에서 `python3 demo/live/setup_ws.py . && python3 demo/live/server.py` 실행 후 http://localhost:8765 접속.
3. 인터넷이나 CLI 없이 볼 때: [`demo/index.html`](demo/index.html) (본 실험 기록 재생).

## 폴더
| 위치 | 내용 |
|---|---|
| `PIPELINE.md` | 실행 지시서. 이 파일과 브리프를 새 대화에 올리면 순서대로 돈다 |
| `data/screening/` | 띱 영상 16편 1차 선별 (틀이 있는가, 브랜드 노출) |
| `data/records/` | 틀이 있는 7편의 레코드 (사람 검수 완료) |
| `skills/stage1_sketch/` | 1단: 브리프 없이 일상극 쓰기 |
| `skills/stage2_overlay/` | 2단: 일상극에 틀 덮어씌우기 — 7편 레코드에서 뽑음. `observations.md`에 분석 전체 |
| `skills/stage3_ad/` | 3단: 브리프에 맞는 극을 골라 광고안으로 — 광고화 방식 6가지는 띱 광고 8편에서 |
| `skills/history/` | 스킬 이전 버전 |
| `prompts/` | 영상 선별·레코드 작성·시청자 에이전트 프롬프트 |
| `runs/` | 시험 가동 01~04, 파일럿 05, 폐기한 06, 본 실험 07의 전체 산출물 |
| `docs/improvements.md` | 사람이 발견한 문제 → 원인 → 고친 것 → 다시 돌린 결과 |
| `demo/storyboard/` | 발표 데모: 브리프 입력부터 광고안·검증까지 본 실험 기록을 재생하는 웹 화면 (`index.html`, 사례 B3·B4) |
| `demo/live/` | 실행형 데모: 새 브리프로 3단(극 고르기 → 광고안)과 판정을 실제로 실행하는 웹 화면. `start.command`로 실행 (Claude Code·Codex CLI 로그인 필요) |
| `prompts/deck/` | 발표 자료 생성 스크립트 (pptxgenjs → Google 슬라이드로 변환) |
| `demo/index.html` | 발표 시연(기록 재생): run 07 Claude 결과를 단계별로 보여 줌. 만든 스크립트 `prompts/demo/` |
| `docs/report.md` | 최종 보고서 (그림: `docs/figures/`) |
| `docs/stage_attribution.md` | 본 실험에서 사람이 짚은 문제가 몇 단계에서 생겼나 |

## 시험 가동
| 번호 | 브리프 | 무엇을 봤나 |
|---|---|---|
| 01 | 보냉 텀블러 | 처음 끝까지 돌아가는지. 소재·브리프가 데이터와 결이 다름을 발견 |
| 02 | 캔커피 | 소재·브리프 수정 후. 같은 일상극의 틀 있음/없음 광고안 비교. 지어낸 장르 규칙 발견 |
| 03 | 캔커피 | 장르 규칙 점검·출력 형식 수정 후. 숨겨진 결말 의미 발견 |
| 04 | 캔커피 | 결말 규칙 + 대화형 극 고르기 후. 결말이 의도대로 읽힘 |
| 05 | 캔커피·편의점 도시락·정산 앱 | 파일럿. 일상극 8편, 사람이 극을 고르고 고침(B1 옷가게×공항 게이트, B3 정산 독촉×재판 선고 뉴스 특보, B2는 맞는 극 없어 뺌). 틀 없는 비교판(CONTROL) 만드는 법 정함. 문제 5~8 발견 |
| 06 | 브리프 6개 | 본 실험 1차. 소재 묶음에 파일럿에서 본 예시를 넣은 탓에 결과가 파일럿과 비슷해져 **폐기** (`runs/06_main/decisions.md`) |
| 07 | 브리프 6개 | 본 실험. 생성 중 사람 개입 없음. 같은 스킬·지시문으로 Claude와 GPT가 각각 1~3단을 돌려 광고안 24편(틀 있음 12 + 틀 없음 12). 판정 에이전트(Claude·GPT 각 24편, Gemini는 사용량 한도로 3편까지)와 실험을 모르는 사람 2명이 P/NP 평가. 기록 `runs/07_decisions.md`, 평가 `runs/07_eval/` |

## 데이터 출처
띱(Deep) 유튜브 채널 공개 영상. 영상 파일은 저장소에 포함하지 않는다. 레코드는 1초 간격 프레임과 화면 자막을 바탕으로 작성하고 사람이 검수했다.
