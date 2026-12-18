# workspace-setup

새 대화를 열 때마다 작업 폴더와 `context.md`를 만들고, 대화 제목까지 한 번에 맞추는 스킬입니다. 비슷한 대화가 쌓이면 최신 날짜 세션으로 합치고, 끝난 세션은 폴더째 비울 수 있습니다.

![workspace-setup 스킬 개요](./assets/overview.jpg)

## 쓰는 이유

대화가 수십 개 쌓이면 어느 작업이 어느 폴더에 들어 있는지 찾기 어렵습니다. 워크스페이스 루트에 폴더가 한 줄로 늘어나면 탐색도 느려집니다. 이 스킬은 대화가 시작될 때 월별 또는 대주제 폴더, 짧은 대화 제목, 요약 메모(`context.md`)를 같이 만들어 두어 몇 달 뒤에 봐도 맥락을 바로 파악하게 합니다.

## 주요 기능

### 세션 초기화

1. 워크스페이스 아래에 `YYYY-MM/<날짜>, <주제>` 폴더를 만듭니다. 대주제(`--category`)를 넘기면 `<대주제>/<날짜>, <주제>` 경로에 만듭니다.
2. 폴더 안에 `context.md`를 생성합니다. 상단에 대주제, `#태그`, 대화 ID를 적고, 본문에 핵심 요약(TL;DR), 목표, 결정 사항, 진행 로그, 관련 파일, 다음 단계를 누적 기록합니다.
3. Antigravity 로컬 API(`ConversationService/UpdateConversation`)를 호출해 현재 대화 제목을 `<날짜>, <주제>`로 바꿉니다. 응답은 HTTP 200과 `Content-Type: application/json`을 함께 검사합니다.

현재 대화에 연결된 폴더가 이미 있으면 새로 만들지 않고 기존 폴더와 `context.md`를 그대로 씁니다.

### 소스코드 프로젝트 보호 (`.sessions/`)

소스코드 프로젝트에서는 대화 기록(`context.md`)이 커밋에 섞이기 쉽습니다. 초기 셋업 때 소스코드 프로젝트(`package.json`, `pyproject.toml`, `go.mod` 등의 매니페스트 또는 소스 파일 3개 이상)를 감지하면 에이전트가 저장 위치를 한 번 되묻습니다.

- **`.sessions/`에 저장 + `.gitignore` 추가(권장)**: 기록을 `.sessions/` 아래에 모으고 `.gitignore`에 `.sessions/`를 자동 추가합니다.
- **`.sessions/` + 로컬 Git 제외(`.git/info/exclude`)**: `.gitignore`를 건드리지 않고 내 로컬에서만 제외하고 싶을 때 선택합니다(`--git-exclude`).
- **루트에 저장**: 기존 방식입니다.

한 번 정하면 다시 묻지 않습니다. `.sessions/`가 있으면 이후 세션은 자동으로 거기에 저장되고, `merge`와 `clean`도 `.sessions/`를 함께 탐색합니다.

```bash
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh --detect          # 감지만
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --sessions # .sessions/ 저장
```

### 유사 세션 병합 (Merge)

비슷한 주제의 대화가 여러 개로 흩어졌을 때 하나로 합칩니다.

1. 입력한 세션 가운데 가장 마지막 날짜의 세션을 유지 대상으로 고릅니다.
2. 나머지 세션의 산출물 파일과 `context.md` 내용(태그, 요약, 결정 사항, 진행 로그, 병합 출처)을 유지 대상에 합칩니다. 이름이 겹치는 파일은 `merged-assets/<원본폴더명>/` 아래에 보존합니다.
3. `--topic`을 주면 유지 대상 폴더 이름과 대화 제목을 새 주제로 바꿉니다.
4. 합치고 난 원본 폴더와 원본 대화 세션을 기본으로 함께 지웁니다. 현재 실행 중인 대화와 유지 대상 대화는 삭제하지 않으며, 대화를 남기고 싶으면 `--keep-conversations`를 줍니다.

### 세션 청소 (Clean)

더 이상 남길 필요 없는 세션 폴더와 내부 파일을 지웁니다.

1. `--current`는 현재 대화 ID(`$ANTIGRAVITY_CONVERSATION_ID`)에 연결된 폴더만 지웁니다.
2. `--all`은 워크스페이스 안의 모든 세션 폴더를 지웁니다. `--dry-run`으로 대상을 먼저 확인하고 `--confirm-all`을 붙여야 실행됩니다. `--delete-conversations`를 함께 주면 현재 대화를 제외한 같은 프로젝트의 다른 대화 세션까지 빠짐없이 삭제합니다. `GEMINI.md`나 `.git` 같은 일반 파일은 건드리지 않습니다.
3. `--orphans`는 사이드바에서 대화를 먼저 지워 로컬 폴더만 남은 고아 폴더를 골라 지웁니다.
4. 세션 폴더를 지운 뒤 상위 월별 폴더나 대주제 폴더가 비면 그 빈 폴더도 같이 지웁니다.

로컬 폴더를 비운 뒤 사용자가 사이드바에서 대화 세션만 삭제하면 기록이 모두 정리됩니다.

## 사용 방법

대화창에서 `/workspace-setup`으로 직접 부르거나, 워크스페이스 루트의 `GEMINI.md`에 규칙을 적어 매 대화 첫 턴에 자동 실행할 수 있습니다.

### `GEMINI.md` 권장 운영 규칙

워크스페이스 루트의 `GEMINI.md`에 아래 두 가지를 함께 적어 두면 불필요한 폴더가 쌓이지 않습니다.

- **날짜 표기 `yy-mm-dd` 통일**: 폴더(`YYYY-MM/YY-MM-DD, <주제>`)와 대화 제목(`YY-MM-DD, <주제>`)의 날짜 형식을 `yy-mm-dd`로 통일합니다.
- **가벼운 질문은 `--title-only` 활용**: 단순 Q&A, 짧은 확인, 설정 점검처럼 파일이나 `context.md`를 남길 필요가 없는 대화는 `--title-only`로 제목만 맞춥니다.

```markdown
1. 날짜 표기는 `yy-mm-dd`로 통일합니다(`--date-format yy-mm-dd`).
2. 작업 대화는 `YYYY-MM/YY-MM-DD, <주제>` 폴더와 `context.md`를 만들고, 대화 제목을 `YY-MM-DD, <주제>`로 설정합니다.
3. 가벼운 질문(단순 Q&A·짧은 확인·설정 점검)은 `--title-only`로 대화 제목만 설정합니다.
```

### 대화창에서 호출

아래처럼 원하는 작업을 붙여서 요청합니다.

```text
/workspace-setup 오늘 블로그 글 초안 정리하자
/workspace-setup 대주제는 GCP, 날짜 형식은 yymmdd로 해서 Gemini API IAM 권한 정리하자
/workspace-setup Google Docs 관련 대화들 하나로 merge 해줘
/workspace-setup clean
/workspace-setup 워크스페이스 전체 세션 clean 해줘
/workspace-setup 지운 대화의 남은 폴더만 clean 해줘
```

### 날짜 형식 프리셋 (`--date-format`)

`2026-12-17` 기준으로 7가지 프리셋을 지원합니다. 지정하지 않으면 `yy-mm-dd`를 씁니다.

| 프리셋 | 예시 | 특징 |
| :--- | :--- | :--- |
| `yy-mm-dd` (기본값) | `26-12-17` | 짧고 시간순으로 정렬됨 |
| `yyyy-mm-dd` | `2026-12-17` | 4자리 연도를 포함한 ISO 8601 표기 |
| `yymmdd` | `261217` | 구분자 없는 6자리, 사이드바에서 주제가 가장 길게 보임 |
| `yyyymmdd` | `20261217` | 구분자 없는 8자리 |
| `mm-dd` | `12-17` | 연도 생략, `YYYY-MM/` 폴더와 함께 쓰기 좋음 |
| `yy.mm.dd` | `26.12.17` | 짧은 점 구분 표기 |
| `yyyy.mm.dd` | `2026.12.17` | 4자리 연도 점 구분 표기 |

### 터미널에서 스크립트 직접 실행

세션 초기화는 [scripts/init_session.sh](./scripts/init_session.sh)로 실행합니다.

```bash
# 기본 (월별 폴더, yy-mm-dd)
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --tags "blog,writing"

# 대주제 폴더 + 날짜 프리셋 지정
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --category "<대주제>" --date-format yymmdd --tags "gcp,iam"

# 폴더·context.md 없이 대화 제목만 변경 (가벼운 질문·단순 Q&A·설정 점검용)
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>" --title-only
```

- `--title-only`: 세션 폴더와 `context.md`를 만들지 않고 현재 대화 제목만 `<날짜>, <주제>`(기본 `yy-mm-dd`)로 바꿉니다. 가벼운 질문, 단순 Q&A, 설정 점검처럼 로컬 폴더를 남길 필요가 없을 때 씁니다.
- `--category "<대주제>"` (별칭 `--group`): `<대주제>/<날짜>, <주제>/` 경로에 폴더를 만듭니다.
- `--date-format <프리셋>`: 위 표의 날짜 형식을 고릅니다.
- `--detect`: 프로젝트 종류와 초기 셋업 여부만 출력하고 종료합니다.
- `--sessions` / `--no-sessions`: 세션을 `.sessions/`에 저장 / 루트에 저장하도록 강제합니다. Git 저장소에서는 기본적으로 `.gitignore`에 `.sessions/`를 자동 추가합니다.
- `--git-exclude`: `.sessions/`를 `.gitignore` 대신 `.git/info/exclude`에 추가합니다(`--gitignore`는 기본 동작 명시용).
- `--list-date-formats`: 지원하는 날짜 프리셋 목록을 출력합니다.
- `--date YYYY-MM-DD`: 오늘 날짜 대신 원하는 날짜를 지정합니다.
- `--root <경로>`: 현재 디렉터리 대신 기준 워크스페이스 경로를 지정합니다.
- `--tags "태그1,태그2"`: `context.md` 상단에 넣을 `#태그`를 지정합니다.

세션 병합은 [scripts/merge_sessions.py](./scripts/merge_sessions.py)로 실행합니다.

```bash
python3 ~/.gemini/config/skills/workspace-setup/scripts/merge_sessions.py \
  "2026-12/26-12-13, 주제A" "2026-12/26-12-16, 주제B" \
  --topic "통합 주제"
```

- `--dry-run`: 파일을 건드리지 않고 병합 계획만 출력합니다.
- `--target <경로>`: 최신 날짜 자동 선택 대신 유지할 폴더를 직접 지정합니다.
- `--keep-conversations`: 병합 원본 대화 세션을 삭제하지 않고 Antigravity에 남깁니다(기본 동작은 원본 대화 세션까지 함께 삭제).

세션 청소는 [scripts/clean_session.py](./scripts/clean_session.py)로 실행합니다.

```bash
# 현재 대화 세션 폴더 삭제
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --current --root "<워크스페이스_루트>"

# 워크스페이스 전체 세션 미리보기 후 일괄 삭제
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --all --root "<워크스페이스_루트>" --dry-run
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --all --root "<워크스페이스_루트>" --confirm-all

# UI에서 이미 지운 대화의 남은 폴더만 정리
python3 ~/.gemini/config/skills/workspace-setup/scripts/clean_session.py --orphans --root "<워크스페이스_루트>"
```

- `--dry-run`: 삭제 대상 경로, 파일 수, 용량만 먼저 출력합니다.
- `--no-prune-parent`: 삭제 후 비어 있는 상위 월별·대주제 폴더를 지우지 않고 남깁니다.
- `--delete-conversations`: 현재 대화가 아닌 다른 세션 폴더를 지울 때 해당 대화 세션도 함께 삭제합니다.

## 생성 결과 예시

기본 실행과 대주제 지정 실행의 폴더 구조는 다음과 같습니다.

```text
# 기본 (월별)
2026-12/
└── 26-12-14, 블로그 글 초안 정리/
    └── context.md

# 대주제 지정 (--category "GCP")
GCP/
└── 26-12-14, Gemini API IAM 권한/
    └── context.md
```

`context.md`에는 아래 여섯 항목이 들어가며 작업이 진행될 때마다 갱신됩니다.

- **핵심 요약 (TL;DR)**: 대화의 결론과 핵심 답변 (1~3줄)
- **목표 (Goal)**: 요청한 목표와 요구사항
- **결정 사항 (Decisions)**: 확정한 방향, 규칙, 선택지
- **진행 로그 (Progress Log)**: 시간순 작업 기록
- **관련 파일 (Files & Artifacts)**: 생성하거나 수정한 파일 경로
- **다음 단계 (Next Steps)**: 남아 있는 작업이나 확인할 사항

## 폴더 구성

- [SKILL.md](./SKILL.md): Antigravity 에이전트 실행 지침
- [README.md](./README.md): 사람용 소개 문서
- [scripts/init_session.sh](./scripts/init_session.sh): 폴더 생성, `context.md` 초기화, 대화 제목 변경 스크립트
- [scripts/merge_sessions.py](./scripts/merge_sessions.py): 유사 세션 병합 및 원본 정리 스크립트
- [scripts/clean_session.py](./scripts/clean_session.py): 현재·전체·고아 세션 폴더 삭제 스크립트
- [assets/overview.jpg](./assets/overview.jpg): 스킬 기능 개요 이미지
