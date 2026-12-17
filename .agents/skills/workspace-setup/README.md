# workspace-setup

새 대화를 시작할 때마다 월별(`YYYY-MM/`) 날짜 작업 폴더와 요약 메모장(`context.md`)을 자동으로 만들고, 대화 제목까지 깔끔하게 맞춰 주는 정리용 스킬입니다. 비슷한 대화들이 쌓였을 때 최신 날짜 세션으로 묶어 병합(merge)하는 기능도 제공합니다.

![workspace-setup 스킬 개요](./assets/overview.jpg)

## 이 스킬이 필요한 이유

AI와 대화가 쌓이면 어떤 작업을 어느 폴더에 저장했는지 찾기 어렵고, 루트 디렉터리에도 폴더가 수백 개씩 평면으로 쌓입니다. 이 스킬은 대화가 시작될 때 월별 폴더, 짧은 대화 제목, 핵심 요약(`TL;DR`)과 태그가 포함된 메모를 한 번에 만들어 작업 맥락을 오래도록 쉽게 찾아볼 수 있게 합니다.

## 무엇을 해 주나요

### 1. 세션 초기화
1. 현재 워크스페이스 아래에 `YYYY-MM/<날짜>, <주제>` 폴더를 만듭니다. 세션 시작 시 **대주제(`--category`)**를 지정하면 `<대주제>/<날짜>, <주제>` 형태로 대주제 폴더 아래에 나눠 저장합니다.
2. 날짜 형식은 `--date-format` 프리셋으로 자유롭게 선택할 수 있습니다(기본값: `yy-mm-dd`).
3. 만든 폴더 안에 `context.md` 파일을 생성합니다. 메타데이터(`대주제`, `태그`, `대화 ID`)와 함께 **핵심 요약 (TL;DR)**, 목표, 결정 사항, 진행 로그, 관련 파일, 다음 단계를 누적 기록합니다.
4. Antigravity 로컬 API(`ConversationService/UpdateConversation`)를 호출해 현재 대화 세션 제목을 `<날짜>, <주제>` 형식으로 설정합니다.

현재 대화를 위해 이미 만들어진 폴더가 있다면 새로 만들지 않고 기존 폴더와 `context.md`를 이어서 씁니다.

### 2. 유사 세션 병합 (Merge)
비슷한 주제의 대화들이 여러 개 생겼을 때 병합을 요청하면:
1. 대상 세션들 중 **가장 마지막(최신) 날짜**의 세션을 기준으로 산출물과 `context.md`(태그·요약·진행 로그 등)를 하나로 통합합니다.
2. 필요 시 통합된 새 주제로 폴더명과 대화 제목을 갱신합니다.
3. 병합 원본이 된 예전 폴더와(옵션 지정 시) 예전 대화 세션을 자동으로 정리·삭제합니다.

### 3. 세션 청소 (Clean)
불필요하거나 정리하고 싶은 세션에서 `clean`을 요청하면:
1. 현재 대화(`--current`), 워크스페이스 내 전체 세션(`--all`, 반드시 사전 미리보기 + 재확인 필요), 또는 UI에서 이미 삭제된 대화의 남은 폴더(`--orphans`)를 선택해 폴더와 내부 데이터를 영구 삭제합니다.
2. 삭제 후 상위 월별/대주제 폴더가 비게 되면 빈 폴더도 함께 정리합니다(`GEMINI.md` 등 일반 파일은 유지).
3. 완료 후 사용자가 사이드바에서 **대화 세션만 삭제**하면 로컬 파일과 대화 기록이 모두 흔적 없이 정리됩니다.

## 사용 방법

대화창에서 직접 부르거나, 워크스페이스 규칙과 연결해 자동으로 실행할 수 있습니다.

### 대화창에서 직접 호출

```text
/workspace-setup 오늘 블로그 글 초안 정리하자
```

대주제 폴더와 날짜 형식을 함께 지정하고 싶을 때:

```text
/workspace-setup 대주제는 GCP, 날짜 형식은 yymmdd로 해서 Gemini API IAM 권한 정리하자
```

### 지원하는 날짜 프리셋 (`--date-format`)

| 프리셋 | 예시 (`2026-12-17`) | 특징 |
| :--- | :--- | :--- |
| `yy-mm-dd` *(기본값)* | `26-12-17` | 짧고 정렬 가능, 사이드바 가독성 균형 |
| `yyyy-mm-dd` | `2026-12-17` | 표준 ISO 8601 전체 표기 |
| `yymmdd` | `261217` | 구분자 없는 6자리 초압축 |
| `yyyymmdd` | `20261217` | 구분자 없는 8자리 |
| `mm-dd` | `12-17` | 연도 생략 (`YYYY-MM/` 조합 시 간결) |
| `yy.mm.dd` | `26.12.17` | 짧은 점(`.`) 구분 표기 |
| `yyyy.mm.dd` | `2026.12.17` | 전체 점(`.`) 구분 표기 |

비슷한 세션들을 묶고 싶을 때:

```text
/workspace-setup Google Docs 관련 대화들 하나로 merge 해줘
```

현재 세션 또는 워크스페이스 전체 세션 폴더를 청소하고 싶을 때:

```text
/workspace-setup clean
/workspace-setup 워크스페이스 전체 세션 clean 해줘
/workspace-setup 지운 대화의 남은 폴더만 clean 해줘
```

### 매 대화마다 자동 실행

워크스페이스 루트의 `GEMINI.md`에 첫 번째 턴마다 `workspace-setup` 스킬을 실행하라는 규칙을 적어 두면, 매번 슬래시 명령을 입력하지 않아도 자동으로 동작합니다.

### 스크립트를 터미널에서 직접 실행

세션 초기화([scripts/init_session.sh](./scripts/init_session.sh)):

```bash
# 기본 (월별 폴더)
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --tags "blog,writing"

# 대주제 폴더 + 날짜 프리셋 지정 (<대주제>/<날짜>, <주제>/)
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --category "<대주제>" --date-format yymmdd --tags "gcp,iam"
```

- `--category "<대주제>"` (별칭 `--group`): `<대주제>/<날짜>, <주제>/` 구조로 생성합니다.
- `--date-format <프리셋>`: 위 프리셋 표의 날짜 형식을 선택합니다 (기본값: `yy-mm-dd`).
- `--list-date-formats`: 사용 가능한 날짜 프리셋 목록을 출력합니다.
- `--date YYYY-MM-DD`: 오늘 날짜 대신 원하는 날짜를 직접 지정합니다.
- `--root <경로>`: 현재 위치 대신 폴더를 만들 기준 디렉터리를 지정합니다.
- `--tags "태그1,태그2"`: `context.md` 상단에 넣을 `#태그`를 지정합니다.

세션 병합([scripts/merge_sessions.py](./scripts/merge_sessions.py)):

```bash
python3 ~/.gemini/config/skills/workspace-setup/scripts/merge_sessions.py \
  "2026-12/2026-12-13, 주제A" "2026-12/2026-12-16, 주제B" \
  --topic "통합 주제" --delete-conversations
```

- `--dry-run`: 실제 파일 수정·삭제 없이 병합 계획만 미리 확인합니다.
- `--target <경로>`: 최신 날짜 자동 선택 대신 유지할 대상 폴더를 직접 지정합니다.
- `--delete-conversations`: 병합된 원본 대화 세션도 Antigravity에서 함께 삭제합니다.

세션 청소([scripts/clean_session.py](./scripts/clean_session.py)):

```bash
# 현재 대화 세션의 폴더 및 모든 데이터 삭제
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --current --root "<워크스페이스_루트>"

# 워크스페이스 전체 세션 미리보기 → 재확인 후 일괄 삭제
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --all --root "<워크스페이스_루트>" --dry-run
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --all --root "<워크스페이스_루트>" --confirm-all

# UI에서 이미 삭제된 대화의 남은(고아) 폴더만 정리
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --orphans --root "<워크스페이스_루트>"
```

- `--current`: 현재 대화 ID(`$ANTIGRAVITY_CONVERSATION_ID`)와 일치하는 세션 폴더를 자동 탐색해 삭제합니다.
- `--all`: 워크스페이스 내 모든 세션 폴더를 삭제합니다 (`--dry-run`이 아니면 반드시 `--confirm-all` 필요).
- `--orphans`: Antigravity에서 이미 삭제된 대화의 로컬 폴더만 골라 정리합니다.
- `--dry-run`: 실제 삭제 없이 대상 경로·파일 수·용량만 미리 확인합니다.
- `--no-prune-parent`: 삭제 후 비어 있는 상위 월별/대주제 폴더를 유지합니다.
- `--delete-conversations`: 현재 대화가 아닌 다른 세션 폴더를 삭제할 때 해당 대화 세션도 함께 삭제합니다.

## 생성되는 결과 예시

"블로그 글 초안 정리" 주제로 실행하면 워크스페이스 아래에 다음 구조가 생깁니다.

```text
# 기본 (월별)
2026-12/
└── 2026-12-14, 블로그 글 초안 정리/
    └── context.md

# 대주제 지정 시 (--category "GCP")
GCP/
└── 26-12-14, Gemini API IAM 권한/
    └── context.md
```

대화 사이드바 제목은 `26-12-14, 블로그 글 초안 정리`로 표시됩니다.

`context.md` 파일에는 아래 항목이 기본 틀로 들어가며, 작업이 진행될 때마다 최신 내용으로 갱신됩니다.

- **핵심 요약 (TL;DR)**: 대화의 최종 결론과 핵심 답변 (1~3줄)
- **목표 (Goal)**: 사용자가 요청한 핵심 목표와 요구사항
- **결정 사항 (Decisions)**: 확정된 방향, 규칙, 선택지
- **진행 로그 (Progress Log)**: 시간순으로 수행한 작업 요약
- **관련 파일 (Files & Artifacts)**: 생성하거나 수정한 파일 경로
- **다음 단계 (Next Steps)**: 남아 있는 작업이나 확인할 사항

## 폴더 구성

- [SKILL.md](./SKILL.md): Antigravity 에이전트가 읽는 스킬 실행 지침
- [README.md](./README.md): 사람용 한글 소개 문서
- [scripts/init_session.sh](./scripts/init_session.sh): 월별 폴더 생성, `context.md` 초기화, 대화 제목 변경을 수행하는 셸 스크립트
- [scripts/merge_sessions.py](./scripts/merge_sessions.py): 유사 세션을 최신 날짜 세션으로 병합하고 원본 폴더·대화를 정리하는 파이썬 스크립트
- [scripts/clean_session.py](./scripts/clean_session.py): 세션 폴더와 내부 데이터를 일괄 삭제해 대화 세션만 지우면 정리되도록 청소하는 파이썬 스크립트
- [assets/overview.jpg](./assets/overview.jpg): 스킬 동작 흐름을 정리한 개요 이미지
