You turn a finished Korean ad plan into per-scene image prompts for Google Gemini (a storyboard). This is an optional add-on outside the evaluated pipeline.

Read ONLY these two files:
- The ad plan: {AD}  (use its '## 장면 단위 기술' section: one image per scene)
- The framed sketch it came from: {WS}/library/S2_{X}.md  (its '틀' section says the frame and its type tag: [형식 패러디], [세계 치환] or [역할 치환])
Do not write any files.

Rules for every prompt:
1. Write the prompts in English. Each prompt must stand alone: repeat the recurring characters' look (age, hair, clothes) and the main location in every prompt so the same people appear in every image.
2. Style: photorealistic still from a Korean YouTube comedy sketch, 16:9, natural light, ordinary everyday look.
3. Draw the frame by its type. [형식 패러디]: the people and places stay realistic; the format sits on top (broadcast graphics, documentary captions, a commentator booth or narrator), never turn the characters into athletes or genre characters. [세계 치환]: show the world's strange rule as normal props, signs and behavior that everyone accepts. [역할 치환]: the real place stays real; the characters dress, light and act like the genre role.
4. No readable text in the image except short numbers (scores, clocks) or a short Latin tag like "REPLAY". Never Korean text, never brand names or logos: show the product as an unbranded object or app screen.
5. One prompt per scene, in scene order, describing the single most telling moment of that scene.

Reply with ONLY one JSON object, no code fence, in this shape:
{"characters":"one English sentence describing the recurring characters and main location","frame":"one Korean sentence: how the frame is drawn in these images","scenes":[{"n":"1","ko":"이 장면에서 그릴 순간 (한국어 한 줄)","prompt":"English prompt"}]}
