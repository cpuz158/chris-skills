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

## 1-1. 소스코드 프로젝트 감지와 `.sessions/` 저장소 (초기 셋업 시 사용자에게 확인)

워크스페이스가 소스코드 프로젝트이면 `context.md` 같은 대화 기록이 Git에 섞이기 쉽습니다. 그래서 **초기 셋업 때 한 번** 사용자에게 저장 위치를 되묻습니다.

1. **감지 (항상 먼저 실행)**: 폴더를 만들기 전에 아래를 실행합니다.
   ```bash
   bash <스킬_폴더_경로>/scripts/init_session.sh --detect --root "<워크스페이스_루트>"
   ```
   출력 예: `PROJECT_KIND=source`, `PROJECT_EVIDENCE=package.json,source-files=12`, `GIT_REPO=yes`, `SETUP_STATE=initial`, `NEEDS_STORAGE_DECISION=yes`
   - `PROJECT_KIND=source`: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `pom.xml` 등 빌드·매니페스트 파일이 있거나 소스 파일(`.py`, `.ts`, `.go`, `.rs` 등)이 3개 이상일 때
   - `SETUP_STATE=initial`: 이 워크스페이스에 이전 세션 폴더(`context.md`)나 `.sessions/`가 아직 없을 때
2. **되묻기**: `NEEDS_STORAGE_DECISION=yes`일 때만 `ask_question`으로 사용자에게 묻습니다. 근거(`PROJECT_EVIDENCE`)와 Git 여부(`GIT_REPO`)를 질문에 함께 알려 줍니다.
   - **(권장) `.sessions/`에 저장하고 `.gitignore`에 추가**: 대화 기록이 `.sessions/` 아래에 쌓이고 `.gitignore`에 `.sessions/`를 자동 추가합니다. (`GIT_REPO=yes`일 때만 추가)
   - **`.sessions/`에 저장하고 로컬에서만 Git 제외 (`.git/info/exclude`)**: `.gitignore` 파일을 건드리지 않고 내 로컬에서만 제외하려는 경우
   - **기존 방식대로 루트에 저장**: `YYYY-MM/` 폴더를 워크스페이스 루트에 만듭니다.
3. **선택 반영**: 세션 초기화(2장)에서 선택에 맞는 옵션을 붙입니다.
   - `.sessions/` + `.gitignore` (기본값) → `--sessions` (`.gitignore`에 `.sessions/` 자동 추가)
   - `.sessions/` + 로컬 제외 → `--sessions --git-exclude` (`.git/info/exclude`에 `.sessions/` 추가, 저장소 파일은 수정되지 않음)
   - 루트 저장 → `--no-sessions`
4. **이후 세션**: `.sessions/`가 이미 있으면 옵션 없이도 자동으로 `.sessions/` 아래에 저장하고 다시 묻지 않습니다. 루트 저장을 선택한 경우에는 첫 세션 폴더가 만들어지므로 `SETUP_STATE=existing`이 되어 다시 묻지 않습니다.
5. `PROJECT_KIND=plain`이거나 `NEEDS_STORAGE_DECISION=no`이면 질문 없이 기존 방식으로 진행합니다.

`.sessions/` 아래 구조는 루트와 같습니다: `.sessions/YYYY-MM/<날짜>, <주제>/` 또는 `.sessions/<대주제>/<날짜>, <주제>/`. `merge`와 `clean`(`--all`, `--orphans`, `--current`)도 `.sessions/`를 자동으로 탐색합니다.

## 2. 폴더 생성, `context.md` 초기화, 대화 세션 제목 변경

대화 시작 시 이 `SKILL.md`가 위치한 스킬 폴더의 [scripts/init_session.sh](./scripts/init_session.sh) 헬퍼 스크립트를 실행합니다:

```bash
# 기본 (월별 폴더, yy-mm-dd)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --tags "태그1,태그2"

# 대주제 + 날짜 프리셋 지정
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --category "<대주제>" --date-format yymmdd --tags "태그1,태그2"

# 폴더·context.md 없이 대화 제목만 변경 (가벼운 질문·단순 Q&A·설정 점검용)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --title-only

# 소스코드 프로젝트: .sessions/ 에 저장하고 .gitignore 에 자동 추가 (1-1장 참고)
bash <스킬_폴더_경로>/scripts/init_session.sh "<주제>" --sessions
```

선택 옵션:
- `--title-only`: 세션 폴더와 `context.md`는 생성하지 않고, 현재 대화 제목(`ConversationService/UpdateConversation`)만 `<날짜>, <주제>`(기본 `yy-mm-dd`)로 변경합니다. 가벼운 질문, 단순 Q&A, 설정 점검처럼 로컬 폴더나 `context.md`를 남길 필요가 없을 때 사용합니다.
- `--category "<대주제>"` (별칭 `--group`): 대주제 하위 폴더 `<대주제>/<날짜>, <주제>/`로 생성하고 `context.md`에 `대주제` 메타데이터를 기록
- `--date-format <프리셋>`: 날짜 형식 프리셋 지정 (`yy-mm-dd`, `yyyy-mm-dd`, `yymmdd`, `yyyymmdd`, `mm-dd`, `yy.mm.dd`, `yyyy.mm.dd` / 기본값: `yy-mm-dd`)
- `--detect`: 폴더를 만들지 않고 프로젝트 종류·Git 여부·초기 셋업 여부·저장 위치 확인 필요 여부(`NEEDS_STORAGE_DECISION`)만 출력 (1-1장)
- `--sessions` / `--no-sessions`: 세션을 `.sessions/` 아래에 저장 / 루트에 저장하도록 강제. 미지정(auto)이면 `.sessions/`가 이미 있을 때만 `.sessions/`를 사용. Git 저장소에서 `.sessions/`를 쓸 때는 기본적으로 `.gitignore`에 `.sessions/`를 자동 추가(이미 제외돼 있으면 건드리지 않음)
- `--git-exclude`: `--sessions`와 함께 쓰면 `.gitignore` 대신 `.git/info/exclude`에 `.sessions/`를 추가 (저장소 파일 미수정, `--gitignore`는 기본 동작 명시용)
- `--list-date-formats`: 사용 가능한 날짜 프리셋 목록 출력
- `--date YYYY-MM-DD`: 날짜를 직접 지정해야 할 때 사용 (기본값: 로컬 오늘 날짜)
- `--root <경로>`: 폴더를 생성할 기준 경로 (기본값: 현재 워크스페이스 루트)
- `--tags "태그1,태그2"`: `context.md` 상단에 기록할 `#태그` 목록 지정

스크립트가 수행하는 작업:
1. `<루트>/<대주제>/<날짜>, <주제>/` (대주제 지정 시) 또는 `<루트>/YYYY-MM/<날짜>, <주제>/` (기본) 디렉터리 생성
2. 해당 폴더 안에 `context.md` 파일 생성 (이미 존재하면 덮어쓰지 않음)
3. `.sessions/` 저장 시 Git 저장소이면 `.sessions/`를 제외 목록에 한 번만 추가 (출력 `GIT_IGNORE=added(...)|already-ignored|not-a-git-repo`)
4. Antigravity `ConversationService/UpdateConversation` API를 호출해 현재 대화(`$ANTIGRAVITY_CONVERSATION_ID`)의 제목(`annotations.title`)을 `<날짜>, <주제>`로 설정

> [!NOTE]
> 만약 샌드박스에서 `ConversationService` 로컬 HTTP 호출이 차단되면(`Port ... not allowed for HTTP` 또는 HTTP 403 등), `conversations` 스킬 안내에 따라 해당 호출만 샌드박스 밖에서 재실행하거나 사용자에게 알립니다.

### 워크스페이스 `GEMINI.md` 권장 규칙

매 대화마다 자동 실행되도록 워크스페이스 루트에 `GEMINI.md`를 둘 때는 아래 두 원칙을 함께 적는 것을 권장합니다.

1. **날짜 표기 `yy-mm-dd` 통일**: 폴더(`YYYY-MM/YY-MM-DD, <주제>`)와 대화 제목(`YY-MM-DD, <주제>`)의 날짜 프리셋을 `yy-mm-dd`로 통일합니다.
2. **가벼운 질문은 `--title-only` 활용**: 단순 Q&A, 짧은 확인, 설정 점검처럼 파일이나 `context.md`를 남길 필요가 없는 대화는 `--title-only`로 제목만 바꿉니다.

```markdown
1. 날짜 표기는 `yy-mm-dd`로 통일합니다(`--date-format yy-mm-dd`).
2. 작업 대화는 `YYYY-MM/YY-MM-DD, <주제>` 폴더와 `context.md`를 만들고, 대화 제목을 `YY-MM-DD, <주제>`로 설정합니다.
3. 가벼운 질문(단순 Q&A·짧은 확인·설정 점검)은 `--title-only`로 대화 제목만 설정합니다.
```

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
     [--keep-conversations] \
     [--dry-run]
   ```
   - 별도 `--target`을 지정하지 않으면 입력된 세션들 중 **가장 마지막(최신) 날짜**의 세션 폴더를 자동으로 유지 대상(target)으로 선택합니다.
   - 병합 대상(source) 폴더의 산출물 파일을 target 폴더로 복사(충돌 시 `merged-assets/<원본폴더명>/` 하위로 보존)합니다.
   - 각 세션의 태그·핵심 요약·목표·결정 사항·진행 로그·관련 파일·다음 단계를 target `context.md`에 통합하고, `병합된 세션 (Merged Sessions)` 섹션에 출처 이력을 남깁니다.
   - `--topic` 지정 시 target 폴더명과 대화 제목(`YY-MM-DD, <새 주제>`)을 함께 갱신합니다.
   - 병합 완료 후 source 폴더와 source 대화 세션(`ConversationService/DeleteConversation`)을 **기본으로 함께 삭제**합니다(현재 실행 중인 대화와 target 대화는 보호하며, 대화를 남기려면 `--keep-conversations` 사용). 만약 샌드박스 차단으로 `SKIPPED_CONVS`에 `failed(...)`가 남으면 해당 `DeleteConversation` 호출만 샌드박스 밖에서 재실행합니다.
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
1. `YYYY-MM/YY-MM-DD, <주제>` (또는 `<대주제>/YY-MM-DD, <주제>`) 폴더가 생성되었는지 확인 (`--title-only`인 경우 미생성이 정상). `.sessions/`를 쓴 경우 같은 구조가 `.sessions/` 아래에 생기고 출력에 `STORAGE=sessions`가 표시되어야 하며, Git 저장소라면 `git status`에 `.sessions/`가 나타나지 않아야 합니다.
2. 폴더 안에 `context.md`가 생성되었는지 확인 (`태그`, `핵심 요약 (TL;DR)` 포함; `--title-only`인 경우 생략)
3. 스크립트 출력에서 대화 세션 제목 변경(`TITLE_UPDATED=ok`, `YY-MM-DD, <주제>`)이 성공했는지 확인
