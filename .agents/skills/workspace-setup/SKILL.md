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

이 스킬은 현재 활성화된 워크스페이스 루트에 월별 작업 폴더(`YYYY-MM/YY-MM-DD, <주제>`), 짧은 대화 세션 제목(`YY-MM-DD, <주제>`), 컨텍스트 마크다운 파일(`context.md`)을 일관되게 구성·유지하며, 요청 시 비슷한 세션을 최신 날짜 세션으로 병합(merge)하거나 청소(clean)합니다.

## 1. 세션 이름 및 경로 규칙

1. 로컬 기준 오늘 날짜를 `YYYY-MM-DD` 형식으로 구합니다.
2. 사용자의 첫 요청에서 핵심 주제를 간결하게 요약해 `<주제>`를 정합니다.
   - 파일/폴더명에 사용할 수 없는 문자(`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`)는 제거하거나 `-`로 대체합니다.
3. **대주제(Category) 및 날짜 프리셋 결정** (세션 시작 시 `/workspace-setup` 호출 시점에 결정):
   - 사용자가 대주제를 지정했거나(예: `/workspace-setup [대주제: GCP] Gemini API IAM 권한`, `/workspace-setup GCP / IAM 정리`), 같은 워크스페이스 내에서 큰 프로젝트/주제 단위로 묶는 경우 `--category "<대주제>"`를 지정합니다.
   - 날짜 표기 형식은 `--date-format <프리셋>`으로 지정할 수 있으며, 미지정 시 기본값 `yy-mm-dd`를 사용합니다. 워크스페이스 `GEMINI.md`에 선호 프리셋이 적혀 있으면 해당 프리셋을 따릅니다.
   - **지원하는 날짜 프리셋 (`2026-12-17` 기준)**:
     | 프리셋 | 예시 | 특징 |
     | :--- | :--- | :--- |
     | `yy-mm-dd` *(기본값)* | `26-12-17` | 짧고 정렬 가능, 사이드바 가독성 균형 |
     | `yyyy-mm-dd` | `2026-12-17` | 표준 ISO 8601 전체 표기 |
     | `yymmdd` | `261217` | 구분자 없는 6자리 초압축 |
     | `yyyymmdd` | `20261217` | 구분자 없는 8자리 |
     | `mm-dd` | `12-17` | 연도 생략 (`YYYY-MM/` 폴더 조합 시 간결) |
     | `yy.mm.dd` | `26.12.17` | 짧은 점(`.`) 구분 표기 |
     | `yyyy.mm.dd` | `2026.12.17` | 전체 점(`.`) 구분 표기 |
4. 경로 및 이름 형식 (`<날짜>`는 선택된 프리셋 적용):
   - **대주제가 있는 경우**: `<루트>/<대주제>/<날짜>, <주제>/` (예: `GCP/26-12-17, Gemini API IAM 권한/`)
   - **대주제가 없는 경우 (기본)**: `<루트>/YYYY-MM/<날짜>, <주제>/` (예: `2026-12/26-12-17, 블로그 글 초안 정리/`)
   - **대화 세션 제목**: `<날짜>, <주제>` (예: `26-12-17, 블로그 글 초안 정리`)
5. **이미 현재 대화를 위해 생성된 폴더가 있다면** 새로 만들지 않고 기존 폴더와 `context.md`를 계속 사용합니다.

## 2. 폴더 생성, `context.md` 초기화, 대화 세션 제목 변경

대화 시작 시 이 `SKILL.md`가 위치한 스킬 폴더의 [scripts/init_session.sh](./scripts/init_session.sh) 헬퍼 스크립트를 실행합니다:

```bash
# 기본 (월별 폴더, yy-mm-dd)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --tags "태그1,태그2"

# 대주제 + 날짜 프리셋 지정
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --category "<대주제>" --date-format yymmdd --tags "태그1,태그2"

# 폴더·context.md 없이 대화 제목만 변경 (설정 점검 등 메타 작업용)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --title-only
```

선택 옵션:
- `--title-only`: 세션 폴더와 `context.md`는 생성하지 않고, 현재 대화 제목(`ConversationService/UpdateConversation`)만 `<날짜>, <주제>`(기본 `yy-mm-dd`)로 변경합니다. 설정 점검이나 간단한 메타 작업처럼 로컬 폴더를 남길 필요가 없을 때 사용합니다.
- `--category "<대주제>"` (별칭 `--group`): 대주제 하위 폴더 `<대주제>/<날짜>, <주제>/`로 생성하고 `context.md`에 `대주제` 메타데이터를 기록
- `--date-format <프리셋>`: 날짜 형식 프리셋 지정 (`yy-mm-dd`, `yyyy-mm-dd`, `yymmdd`, `yyyymmdd`, `mm-dd`, `yy.mm.dd`, `yyyy.mm.dd` / 기본값: `yy-mm-dd`)
- `--list-date-formats`: 사용 가능한 날짜 프리셋 목록 출력
- `--date YYYY-MM-DD`: 날짜를 직접 지정해야 할 때 사용 (기본값: 로컬 오늘 날짜)
- `--root <경로>`: 폴더를 생성할 기준 경로 (기본값: 현재 워크스페이스 루트)
- `--tags "태그1,태그2"`: `context.md` 상단에 기록할 `#태그` 목록 지정

스크립트가 수행하는 작업:
1. `<루트>/<대주제>/<날짜>, <주제>/` (대주제 지정 시) 또는 `<루트>/YYYY-MM/<날짜>, <주제>/` (기본) 디렉터리 생성
2. 해당 폴더 안에 `context.md` 파일 생성 (이미 존재하면 덮어쓰지 않음)
3. Antigravity `ConversationService/UpdateConversation` API를 호출해 현재 대화(`$ANTIGRAVITY_CONVERSATION_ID`)의 제목(`annotations.title`)을 `<날짜>, <주제>`로 설정

> [!NOTE]
> 만약 샌드박스에서 `ConversationService` 로컬 HTTP 호출이 차단되면(`Port ... not allowed for HTTP` 또는 HTTP 403 등), `conversations` 스킬 안내에 따라 해당 호출만 샌드박스 밖에서 재실행하거나 사용자에게 알립니다.

## 3. 작업 산출물 및 컨텍스트 지속 저장 (`context.md`)

대화가 진행되는 동안 중요한 단계마다 `<폴더>/context.md`를 지속적으로 업데이트합니다:

- **메타데이터**: `생성 일시`, `주제`, `태그` (`#키워드` 2~4개), `대화 ID`
- **핵심 요약 (TL;DR)**: 이 대화의 최종 결론·핵심 답변을 1~3줄로 압축 (오랜 시간 뒤 다시 볼 때 가장 먼저 읽는 영역)
- **목표 (Goal)**: 사용자가 요청한 핵심 목표와 요구사항
- **결정 사항 (Decisions)**: 확정된 설계, 규칙, 선택지
- **진행 로그 (Progress Log)**: 시간순으로 수행한 작업 요약
- **관련 파일 (Files & Artifacts)**: 생성/수정한 파일 경로 목록
- **다음 단계 (Next Steps)**: 남아 있는 작업이나 후속 확인 사항

대화의 핵심 산출물이나 메모도 별도 지시가 없다면 해당 `YYYY-MM/YY-MM-DD, <주제>/` (또는 `<대주제>/YY-MM-DD, <주제>/`) 폴더 아래에 정리합니다.

## 4. 유사 세션 병합 (Merge)

사용자가 비슷한 대화들을 하나로 묶어 달라고 요청할 때(예: `"비슷한 대화들 merge 해줘"`, `"Google Docs 관련 세션 하나로 합쳐줘"`), 다음 절차로 병합합니다:

1. **후보 탐색 및 확인**:
   - `<루트>/YYYY-MM/*/context.md` 및 `<루트>/<대주제>/*/context.md`를 스캔해 병합 대상 세션들을 찾습니다.
   - 사용자가 특정 세션들을 명시하지 않았다면, 병합 대상 목록과 **최신 날짜 기준 유지될 대상(target) 세션**을 먼저 제시하고 확인을 받습니다. (병합 대상 폴더와 대화 세션은 영구 삭제되므로 주의합니다.)
2. **병합 스크립트 실행** ([scripts/merge_sessions.py](./scripts/merge_sessions.py)):
   ```bash
   python3 <스킬_폴더_경로>/scripts/merge_sessions.py \
     "<세션폴더1>" "<세션폴더2>" \
     [--topic "<통합된_새_주제>"] \
     [--delete-conversations] \
     [--dry-run]
   ```
   - 별도 `--target`을 지정하지 않으면 입력된 세션들 중 **가장 마지막(최신) 날짜**의 세션 폴더를 자동으로 유지 대상(target)으로 선택합니다.
   - 병합 대상(source) 폴더의 산출물 파일을 target 폴더로 복사(충돌 시 `merged-assets/<원본폴더명>/` 하위로 보존)합니다.
   - 각 세션의 태그·핵심 요약·목표·결정 사항·진행 로그·관련 파일·다음 단계를 target `context.md`에 통합하고, `병합된 세션 (Merged Sessions)` 섹션에 출처 이력을 남깁니다.
   - `--topic` 지정 시 target 폴더명과 대화 제목(`YY-MM-DD, <새 주제>`)을 함께 갱신합니다.
   - 병합 완료 후 source 폴더를 삭제하고, `--delete-conversations` 옵션이 켜져 있으면 `ConversationService/DeleteConversation` API로 source 대화 세션도 함께 삭제합니다(현재 실행 중인 대화와 target 대화는 보호).
3. **요약 다듬기**:
   - 스크립트 실행 직후 target `context.md`의 `핵심 요약 (TL;DR)`과 중복 항목을 깔끔하게 한 번 정리해 가독성을 높입니다.

## 5. 세션 청소 (Clean)

사용자가 현재 세션, 특정 세션, 또는 **워크스페이스의 모든 세션** 폴더와 데이터를 삭제해 달라고 요청할 때(예: `"/workspace-setup clean"`, `"워크스페이스 전체 세션 clean 해줘"`, `"지운 대화의 남은 폴더만 clean 해줘"`), 다음 절차로 청소합니다:

1. **범위 확인 및 재확인 (중요)**:
   - **현재 세션만 삭제 (`--current`)**: 사용자가 현재 세션 삭제를 명확히 요청했다면 바로 실행하거나, 애매하면 대상 폴더와 파일 수를 먼저 안내합니다.
   - **워크스페이스 전체 세션 삭제 (`--all`) — 반드시 2단계 재확인 필수**:
     1. 먼저 `--all --root "<루트>" --dry-run --delete-conversations`로 삭제 대상 세션 폴더 목록, 총 폴더 수, 총 파일 수·용량, 그리고 삭제 가능한 프로젝트 내 다른 대화 세션 수를 조회해 사용자에게 보여줍니다.
     2. 사용자에게 삭제 여부와 함께 범위를 **반드시 명시적으로 재확인**합니다:
        - **(a) 로컬 세션 폴더만 삭제** (`--all --confirm-all`)
        - **(b) 로컬 세션 폴더 + 현재 대화를 제외한 프로젝트 내 다른 대화 세션까지 전부 삭제** (`--all --confirm-all --delete-conversations`)
     3. 사용자가 선택한 범위로만 실행합니다. (`GEMINI.md`, `.git` 등 일반 워크스페이스 파일과 현재 실행 중인 대화 세션은 보호합니다.)
   - **고아 폴더 정리 (`--orphans`)**: 사용자가 사이드바에서 대화를 먼저 삭제해 로컬 폴더만 남은 경우, `--orphans --dry-run`으로 확인 후 정리할 수 있습니다.
2. **청소 스크립트 실행** ([scripts/clean_session.py](./scripts/clean_session.py)):
   ```bash
   # 현재 대화($ANTIGRAVITY_CONVERSATION_ID)의 세션 폴더 삭제
   python3 <스킬_폴더_경로>/scripts/clean_session.py --current --root "<워크스페이스_루트>"

   # 워크스페이스 전체 세션 폴더 미리보기 → 재확인 후 실행
   python3 <스킬_폴더_경로>/scripts/clean_session.py --all --root "<워크스페이스_루트>" --dry-run
   python3 <스킬_폴더_경로>/scripts/clean_session.py --all --root "<워크스페이스_루트>" --confirm-all [--delete-conversations]

   # 이미 UI에서 삭제된 대화의 남은(고아) 폴더만 정리
   python3 <스킬_폴더_경로>/scripts/clean_session.py --orphans --root "<워크스페이스_루트>" [--dry-run]
   ```
   - 대상 세션 폴더와 그 안의 모든 파일·하위 폴더를 영구 삭제합니다.
   - 삭제 후 상위 월별(`YYYY-MM/`) 또는 대주제(`<대주제>/`) 폴더가 비게 되면 빈 상위 폴더도 함께 정리합니다(`--no-prune-parent`로 끌 수 있음).
   - 현재 실행 중인 대화 세션 자체는 보호되므로 삭제하지 않습니다.
3. **종료 안내 (중요)**:
   - **현재 세션이 삭제 대상에 포함되었다면 `clean` 실행 직후 해당 세션의 폴더나 `context.md`를 절대 다시 생성·업데이트하지 않습니다.**
   - 삭제된 폴더 수·파일 수·정리된 용량을 보고하고, *"이제 사이드바에서 대화 세션만 삭제하시면 모든 흔적이 정리됩니다."*라고 안내합니다.

## 6. 검증

초기화 직후 다음을 확인합니다:
1. `YYYY-MM/YY-MM-DD, <주제>` (또는 `<대주제>/YY-MM-DD, <주제>`) 폴더가 생성되었는지 확인 (`--title-only`인 경우 미생성이 정상)
2. 폴더 안에 `context.md`가 생성되었는지 확인 (`태그`, `핵심 요약 (TL;DR)` 포함; `--title-only`인 경우 생략)
3. 스크립트 출력에서 대화 세션 제목 변경(`TITLE_UPDATED=ok`, `YY-MM-DD, <주제>`)이 성공했는지 확인
