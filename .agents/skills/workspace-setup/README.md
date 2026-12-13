# workspace-setup

새 대화를 시작할 때마다 날짜별 작업 폴더와 메모장(`context.md`)을 자동으로 만들고, 대화 제목까지 똑같이 맞춰 주는 정리용 스킬입니다.

![workspace-setup 스킬 개요](./assets/overview.jpg)

## 이 스킬이 필요한 이유

AI와 대화가 쌓이면 어떤 작업을 어느 폴더에 저장했는지 찾기 어렵습니다. 대화 목록에서도 예전 기록의 주제를 한눈에 구분하기 힘듭니다. 이 스킬은 대화가 시작될 때 폴더, 대화 제목, 요약 메모를 한 번에 만들어 작업 맥락을 한곳에 묶어 둡니다.

## 무엇을 해 주나요

이 스킬을 실행하면 다음 세 가지 작업이 순서대로 진행됩니다.

1. 현재 워크스페이스 아래에 `YYYY-MM-DD, <주제>` 이름으로 새 폴더를 만듭니다. 파일 이름에 쓸 수 없는 특수문자(`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`)는 `-`로 바꿉니다.
2. 만든 폴더 안에 `context.md` 파일을 생성합니다. 대화가 진행되는 동안 목표, 결정 사항, 진행 로그, 관련 파일, 다음 단계를 이 파일에 계속 누적해 기록합니다.
3. Antigravity 로컬 API(`ConversationService/UpdateConversation`)를 호출해 현재 대화 세션의 제목을 폴더 이름과 같은 `YYYY-MM-DD, <주제>`로 바꿉니다.

현재 대화를 위해 이미 만들어진 폴더가 있다면 새로 만들지 않고 기존 폴더와 `context.md`를 이어서 씁니다.

## 사용 방법

대화창에서 직접 부르거나, 워크스페이스 규칙과 연결해 자동으로 실행할 수 있습니다.

### 대화창에서 직접 호출

대화 첫 메시지에 `/workspace-setup`을 붙여서 요청합니다.

```text
/workspace-setup 오늘 블로그 글 초안 정리하자
```

### 매 대화마다 자동 실행

워크스페이스 루트의 `GEMINI.md`에 첫 번째 턴마다 `workspace-setup` 스킬을 실행하라는 규칙을 적어 두면, 매번 슬래시 명령을 입력하지 않아도 자동으로 동작합니다.

### 스크립트를 터미널에서 직접 실행

내부 헬퍼 스크립트([scripts/init_session.sh](./scripts/init_session.sh))를 직접 실행할 수도 있습니다.

```bash
bash ~/.gemini/config/skills/workspace-setup/scripts/init_session.sh "<주제>"
```

필요할 때 쓸 수 있는 선택 옵션은 두 가지입니다.

- `--date YYYY-MM-DD`: 오늘 날짜 대신 원하는 날짜를 직접 지정합니다.
- `--root <경로>`: 현재 위치 대신 폴더를 만들 기준 디렉터리를 지정합니다.

## 생성되는 결과 예시

"블로그 초안 정리" 주제로 실행하면 워크스페이스 아래에 다음 구조가 생깁니다.

```text
2026-12-13, 블로그 초안 정리/
└── context.md
```

`context.md` 파일에는 아래 다섯 항목이 기본 틀로 들어가며, 작업이 끝날 때마다 최신 내용으로 갱신됩니다.

- **목표 (Goal)**: 사용자가 요청한 핵심 목표와 요구사항
- **결정 사항 (Decisions)**: 확정된 방향, 규칙, 선택지
- **진행 로그 (Progress Log)**: 시간순으로 수행한 작업 요약
- **관련 파일 (Files & Artifacts)**: 생성하거나 수정한 파일 경로
- **다음 단계 (Next Steps)**: 남아 있는 작업이나 확인할 사항

## 폴더 구성

- [SKILL.md](./SKILL.md): Antigravity 에이전트가 읽는 스킬 실행 지침
- [README.md](./README.md): 사람용 한글 소개 문서
- [scripts/init_session.sh](./scripts/init_session.sh): 폴더 생성, `context.md` 초기화, 대화 제목 변경을 수행하는 셸 스크립트
- [assets/overview.jpg](./assets/overview.jpg): 스킬 동작 흐름을 정리한 개요 이미지
