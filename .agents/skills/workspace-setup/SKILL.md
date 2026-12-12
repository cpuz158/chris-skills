---
name: workspace-setup
description: >-
  Initializes a conversation workspace by creating a `yyyy-mm-dd, <주제>` folder
  in the active workspace root, renaming the conversation session title to match
  `yyyy-mm-dd, <주제>`, and creating and continuously updating a `context.md`
  file inside that folder to preserve conversation context. Use when explicitly
  invoked (e.g. `/workspace-setup`), when required by workspace rules, or when
  starting a structured session that needs a dated folder and `context.md`.
---

# Workspace Setup

이 스킬은 현재 활성화된 워크스페이스 루트에 작업 폴더(`yyyy-mm-dd, <주제>`), 대화 세션 제목, 컨텍스트 마크다운 파일(`context.md`)을 일관되게 구성하고 유지합니다. 어느 프로젝트에서든 `/workspace-setup`으로 호출하거나 워크스페이스 규칙(`GEMINI.md`)과 연동해 사용할 수 있습니다.

## 1. 세션 이름 결정 (`yyyy-mm-dd, <주제>`)

1. 로컬 기준 오늘 날짜를 `YYYY-MM-DD` 형식으로 구합니다.
2. 사용자의 첫 요청에서 핵심 주제를 간결하게 요약해 `<주제>`를 정합니다.
   - 파일/폴더명에 사용할 수 없는 문자(`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`)는 제거하거나 `-`로 대체합니다.
3. 최종 이름 형식: `YYYY-MM-DD, <주제>` (예: `2026-12-13, daily 워크스페이스 설정`).
4. **이미 현재 대화를 위해 생성된 폴더가 있다면** 새로 만들지 않고 기존 폴더와 `context.md`를 계속 사용합니다.

## 2. 폴더 생성, `context.md` 초기화, 대화 세션 제목 변경

대화 시작 시 이 `SKILL.md`가 위치한 스킬 폴더의 [scripts/init_session.sh](./scripts/init_session.sh) 헬퍼 스크립트를 실행합니다:

```bash
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>"
# 예(로컬 글로벌 스킬): bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>"
```

선택 옵션:
- `--date YYYY-MM-DD`: 날짜를 직접 지정해야 할 때 사용 (기본값: 로컬 오늘 날짜)
- `--root <경로>`: 폴더를 생성할 기준 경로 (기본값: 현재 워크스페이스 루트)

스크립트가 수행하는 작업:
1. `<루트>/YYYY-MM-DD, <주제>/` 디렉터리 생성
2. `<루트>/YYYY-MM-DD, <주제>/context.md` 파일 생성 (이미 존재하면 덮어쓰지 않음)
3. Antigravity `ConversationService/UpdateConversation` API를 호출해 현재 대화(`$ANTIGRAVITY_CONVERSATION_ID`)의 제목(`annotations.title`)을 `YYYY-MM-DD, <주제>`로 설정

> [!NOTE]
> 만약 샌드박스에서 `ConversationService` 로컬 HTTP 호출이 차단되면(`Port ... not allowed for HTTP` 또는 HTTP 403 등), `conversations` 스킬 안내에 따라 해당 호출만 샌드박스 밖에서 재실행하거나 사용자에게 알립니다.

## 3. 작업 산출물 및 컨텍스트 지속 저장 (`context.md`)

대화가 진행되는 동안 중요한 단계마다 `<폴더>/context.md`를 지속적으로 업데이트합니다:

- **목표 (Goal)**: 사용자가 요청한 핵심 목표와 요구사항
- **결정 사항 (Decisions)**: 확정된 설계, 규칙, 선택지
- **진행 로그 (Progress Log)**: 시간순으로 수행한 작업 요약
- **관련 파일 (Files & Artifacts)**: 생성/수정한 파일 경로 목록
- **다음 단계 (Next Steps)**: 남아 있는 작업이나 후속 확인 사항

대화의 핵심 산출물이나 메모도 별도 지시가 없다면 해당 `YYYY-MM-DD, <주제>/` 폴더 아래에 정리합니다.

## 4. 검증

초기화 직후 다음을 확인합니다:
1. `YYYY-MM-DD, <주제>` 폴더가 생성되었는지 확인
2. 폴더 안에 `context.md`가 생성되었는지 확인
3. 스크립트 출력에서 대화 세션 제목 변경(`TITLE_UPDATED=ok`)이 성공했는지 확인
