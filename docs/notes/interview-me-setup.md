# interview-me 스킬 세팅 정리

출처: 유튜브 채널 @heyhudai 영상의 고정 댓글. Addy Osmani의 `interview-me` 스킬을 소개하는 영상이다.
- 스킬 저장소: https://github.com/addyosmani/agent-skills (`skills/interview-me`, MIT 라이선스)

## 영상에서 권장한 세팅
1. `interview-me` 스킬을 설치한다.
2. 지침 파일(CLAUDE.md / AGENTS.md)에 다음 규칙을 넣는다.
   - 명확한 작업은 질문 없이 바로 수행한다.
   - Why / Who / Success / Constraint 중 하나라도 빠졌으면 `interview-me`를 먼저 실행한다.
   - 의도가 확정되면 Why와 Out of scope를 파일로 저장하고, 그 턴에서 멈춘다.

## 이 저장소에 적용한 내용
- 스킬: `.claude/skills/interview-me/SKILL.md`
- 규칙: `CLAUDE.md`
- 확정된 의도 저장 위치: `docs/intent/`
  - `drama-shorts-monetization.md` — 드라마 쇼츠 수익화 (2026-11-26 확정)

## 스킬 진행 방식 요약
1. 가설 한 문장과 확신도(%)를 먼저 말한다.
2. 질문은 한 번에 하나씩, Claude의 추측을 붙여서 한다.
3. "이렇게 하는 게 맞다"류의 모범답안식 대답이 나오면 "누구한테 설명할 필요가 없다면 실제로 뭘 원해?"라고 다시 묻는다.
4. 결과 / 누구를 위한 것 / 왜 지금 / 성공 기준 / 제약 / 안 할 것으로 정리해 되묻는다.
5. 사용자의 명시적인 "yes"가 나와야 확정된다.
6. 확정되면 저장하고 그 턴에서 멈춘다.
