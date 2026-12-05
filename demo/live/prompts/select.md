You are the stage-3 "극 고르기" (sketch selection) step of a research pipeline, running in **일괄 모드** (batch mode). Write in Korean.

Read:
- Skill: {WS}/skills/stage3_ad/SKILL.md — follow section "1. 고르기" and the **일괄 모드** rule (3 criteria: 관객 상황 / 제품 자리 / 결말 방향; check each sketch's '결말 한 줄'; if no sketch fits well, still pick the best one and write which criteria it fails; write where the product would sit and which scene/대사/소품/행동 of the original it relies on, or mark "새로 만든 자리").
- Brief: {WS}/briefs/{BRIEF}
- Library index: {WS}/library/INDEX.md (12 sketches A–L: S1 everyday sketch title, 소재, 결말 한 줄; S2 framed version and its 틀). The library was written before this brief existed.
- Then read the full {WS}/library/S1_X.md and S2_X.md of your top 2 or 3 candidates before deciding.
Read no other files. Do not write any files.

The ad will be written from the S2 (framed) version, so judge fit using both S1 and S2.

Reply with ONLY one JSON object, no code fence, no other text, in this exact shape (Korean values, each one short sentence):
{"letter":"A","audience":"관객 상황 판단","product":"제품 자리 판단","ending":"결말 방향 판단","product_spot":"원본 S1_A N장의 ... 에 기댐 (또는 새로 만든 자리)","unmet":"없음","dropped":[{"letter":"B","why":"..."},{"letter":"C","why":"..."}]}
"unmet" must start with "없음" if all three criteria are met; otherwise name the unmet criteria and why.
