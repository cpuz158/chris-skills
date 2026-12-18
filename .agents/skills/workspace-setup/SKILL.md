---
name: workspace-setup
description: >-
  Initializes and maintains a structured conversation workspace by creating a
  `YYYY-MM/<날짜>, <주제>` folder (or `<대주제>/<날짜>, <주제>` when a major
  topic/category is specified) in the active workspace root, renaming the
  conversation session title to match, maintaining a structured `context.md`
  (with TL;DR summary and tags), merging similar sessions into the latest-dated
  session upon request, and cleaning (deleting) a session's folder and all its
  data on demand. Use when explicitly invoked (e.g. `/workspace-setup`), when
  required by workspace rules, or when merging or cleaning sessions.
---

# Workspace Setup

활성 워크스페이스에 세션 폴더(`YYYY-MM/YY-MM-DD, <주제>` 또는 `<대주제>/YY-MM-DD, <주제>`), 대화 제목(`YY-MM-DD, <주제>`), `context.md`를 생성·유지하고, 요청 시 유사 세션을 병합(merge)하거나 청소(clean)합니다. 사람용 안내와 `GEMINI.md` 권장 템플릿은 [README.md](./README.md)에 있습니다.

## 1. 세션 이름 및 초기 저장 위치 결정

1. 첫 요청에서 `<주제>`를 간결하게 정합니다. 대주제가 명시되면 `--category "<대주제>"`를 붙입니다.
2. 날짜 프리셋 기본값은 `yy-mm-dd`입니다(`--date-format` 지원: `yy-mm-dd`, `yyyy-mm-dd`, `yymmdd`, `yyyymmdd`, `mm-dd`, `yy.mm.dd`, `yyyy.mm.dd`). `GEMINI.md`에 선호 프리셋이 있으면 따릅니다.
3. **이미 현재 대화를 위해 생성된 폴더가 있다면** 새로 만들지 않고 기존 폴더와 `context.md`를 계속 사용합니다.
4. **가벼운 질문(단순 Q&A, 짧은 확인, 설정 점검 등)**처럼 파일이나 `context.md`를 남길 필요가 없으면 `--title-only`로 대화 제목만 설정합니다.
5. **소스코드 프로젝트 감지 (폴더 생성 전 항상 실행)**:
   ```bash
   bash <스킬_폴더_경로>/scripts/init_session.sh --detect --root "<워크스페이스_루트>"
   ```
   - `NEEDS_STORAGE_DECISION=yes`일 때만 `ask_question`으로 저장 위치를 묻고 근거(`PROJECT_EVIDENCE`, `GIT_REPO`)를 함께 알립니다:
     - **(권장) `.sessions/` + `.gitignore` 자동 추가** → `--sessions`
     - **`.sessions/` + 로컬 제외(`.git/info/exclude`)** → `--sessions --git-exclude`
     - **기존 방식대로 루트에 저장** → `--no-sessions`
   - `NEEDS_STORAGE_DECISION=no`이면 질문 없이 진행합니다(`.sessions/`가 이미 있으면 자동 사용).

## 2. 세션 초기화 ([scripts/init_session.sh](./scripts/init_session.sh))

```bash
# 기본 (월별 폴더, yy-mm-dd)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --tags "태그1,태그2"

# 대주제 + 날짜 프리셋 / 소스코드 프로젝트(.sessions/) / 제목만 변경
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --category "<대주제>" --date-format yymmdd --tags "태그1,태그2"
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --sessions
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --title-only
```

전체 옵션은 `init_session.sh --help`와 `--list-date-formats`로 확인합니다.

> [!NOTE]
> 샌드박스에서 `ConversationService` 로컬 HTTP 호출이 차단되면(`Port ... not allowed for HTTP` 또는 HTTP 403 등), `conversations` 스킬 안내에 따라 해당 호출만 샌드박스 밖에서 재실행하거나 사용자에게 알립니다.

## 3. `context.md` 지속 업데이트

작업이 진행될 때마다 `context.md`의 다음 항목을 최신 상태로 유지합니다: `태그` (`#키워드` 2~4개), `핵심 요약 (TL;DR)` (1~3줄), `목표 (Goal)`, `결정 사항 (Decisions)`, `진행 로그 (Progress Log)`, `관련 파일 (Files & Artifacts)`, `다음 단계 (Next Steps)`. 별도 지시가 없는 산출물도 세션 폴더 아래에 둡니다.

## 4. 유사 세션 병합 ([scripts/merge_sessions.py](./scripts/merge_sessions.py))

1. `<루트>/YYYY-MM/*/context.md`, `<루트>/<대주제>/*/context.md`(및 `.sessions/` 하위)를 스캔합니다. 사용자가 대상을 명시하지 않았으면 병합 후보와 **최신 날짜 기준 유지 대상(target)**을 먼저 보여주고 확인을 받습니다.
2. 병합 실행:
   ```bash
   python3 <스킬_폴더_경로>/scripts/merge_sessions.py \
     "<세션폴더1>" "<세션폴더2>" [--target "<유지폴더>"] [--topic "<새_주제>"] [--keep-conversations] [--dry-run]
   ```
   - 기본으로 최신 날짜 세션을 target으로 삼고, source 산출물(충돌 시 `merged-assets/<원본폴더명>/`)과 `context.md`를 합친 뒤 source 폴더(빈 상위 폴더 포함)와 source 대화 세션(`DeleteConversation`)을 함께 삭제합니다(현재 대화와 target 대화는 보호, 대화 유지 시 `--keep-conversations`).
   - 샌드박스 차단으로 `SKIPPED_CONVS`에 `failed(...)`가 남으면 해당 `DeleteConversation` 호출만 샌드박스 밖에서 재실행합니다.
3. 병합 직후 target `context.md`의 `핵심 요약 (TL;DR)`과 중복 항목을 다듬습니다.

## 5. 세션 청소 ([scripts/clean_session.py](./scripts/clean_session.py))

```bash
python3 <스킬_폴더_경로>/scripts/clean_session.py --current --root "<워크스페이스_루트>"
python3 <스킬_폴더_경로>/scripts/clean_session.py --all --root "<워크스페이스_루트>" --dry-run --delete-conversations
python3 <스킬_폴더_경로>/scripts/clean_session.py --all --root "<워크스페이스_루트>" --confirm-all [--delete-conversations]
python3 <스킬_폴더_경로>/scripts/clean_session.py --orphans --root "<워크스페이스_루트>" [--dry-run]
```

- **`--all`은 반드시 2단계 재확인**: `--dry-run --delete-conversations`로 폴더 수·파일 수·용량·삭제 가능한 다른 대화 수를 먼저 보여준 뒤, **(a) 로컬 폴더만 삭제(`--all --confirm-all`)** 또는 **(b) 로컬 폴더 + 현재 대화를 제외한 프로젝트 내 다른 대화까지 삭제(`--all --confirm-all --delete-conversations`)** 중 선택을 확인하고 실행합니다.
- **현재 세션이 삭제되었다면 `clean` 직후 해당 폴더나 `context.md`를 절대 다시 생성·갱신하지 않습니다.** 삭제 결과를 보고하고, 사이드바에서 현재 대화 세션만 삭제하면 완전히 정리된다고 안내합니다.

## 6. 초기화 직후 검증

1. 폴더와 `context.md` 생성 여부 확인(`--title-only`는 미생성이 정상; `.sessions/` 사용 시 `STORAGE=sessions` 및 `git status`에 `.sessions/` 미노출 확인).
2. `TITLE_UPDATED=ok` 확인.
