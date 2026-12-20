# chris-skills

Antigravity에서 반복 작업을 자동화하고 문서나 아이디어를 시각화하기 위해 직접 만들고 관리하는 커스텀 스킬 저장소입니다. 모든 스킬은 `.agents/skills/` 아래에 모여 있으며, 각 폴더 안의 `README.md`에서 쉬운 설명과 사용 예시를 볼 수 있습니다.

## 포함된 스킬 한눈에 보기

| 스킬 이름 | 한 줄 소개 | 상세 설명 | 스킬 지침 | 예시 |
| :--- | :--- | :--- | :--- | :--- |
| `workspace-setup` | 새 대화를 시작할 때마다 월별·대주제 폴더, `context.md`(TL;DR·태그), 날짜 프리셋 제목, 유사 세션 병합을 자동으로 관리합니다. | [README.md](./.agents/skills/workspace-setup/README.md) | [SKILL.md](./.agents/skills/workspace-setup/SKILL.md) | [examples/](./.agents/skills/workspace-setup/examples/) |
| `pastel-sketch-diagram` | 긴 글과 구조를 10가지 레이아웃과 자유 색상 테마의 16:9 손그림 인포그래픽으로 그려 줍니다. | [README.md](./.agents/skills/pastel-sketch-diagram/README.md) | [SKILL.md](./.agents/skills/pastel-sketch-diagram/SKILL.md) | [examples/](./.agents/skills/pastel-sketch-diagram/examples/) |

## 사용 및 관리 방법

### Remote Agent에서 사용하기

Remote 프로젝트에 이 저장소(`cpuz158/chris-skills`)를 연결하면 Antigravity가 `.agents/skills/` 아래에 있는 스킬을 자동으로 인식합니다.

### 로컬(WSL 및 PC)에서 심볼릭 링크로 관리하기

로컬에서는 이 저장소를 고정 경로(`~/code/chris-skills`)에 받아 두고, Antigravity 전역 스킬 폴더(`~/.gemini/config/skills/`)에 심볼릭 링크로 연결해 관리합니다. 파일을 복사하지 않으므로 어느 경로에서 스킬을 수정해도 `~/code/chris-skills`의 Git 변경 이력에 바로 잡힙니다.

```bash
git clone git@github.com:cpuz158/chris-skills.git ~/code/chris-skills

ln -sfn ~/code/chris-skills/.agents/skills/workspace-setup ~/.gemini/config/skills/workspace-setup
ln -sfn ~/code/chris-skills/.agents/skills/pastel-sketch-diagram ~/.gemini/config/skills/pastel-sketch-diagram
```

`~/.gemini/config/skills/` 아래에 같은 이름의 일반 폴더가 이미 있다면, 링크를 걸기 전에 해당 복사본 폴더를 먼저 지워야 합니다. 특정 프로젝트에서만 쓰고 싶다면 원하는 스킬 폴더를 `<프로젝트>/.agents/skills/` 아래에 복사하거나 링크합니다.

### 새 대화 시작 시 업데이트 자동 확인 (`SessionStart` 훅)

`plugins/chris-skills-update/` 플러그인을 전역 플러그인 폴더에 심볼릭 링크로 연결하면, 새 대화가 시작될 때 캐시(기본 12시간 TTL) 기반으로 원격 `origin`의 최신 커밋 여부를 확인하고 업데이트가 있을 때 사용자에게 물어봅니다.

```bash
ln -sfn ~/code/chris-skills/plugins/chris-skills-update ~/.gemini/config/plugins/chris-skills-update
```

- 확인 주기는 `CHRIS_SKILLS_CHECK_TTL`(초, 기본 `43200`) 환경 변수로 조정할 수 있습니다.
- 오프라인이거나 로컬이 이미 최신(또는 ahead)이면 아무 알림 없이 조용히 통과합니다.

## 프리뷰 카탈로그 자동 생성

새 스킬을 추가하거나 `examples/` 샘플을 바꾼 뒤 아래 스크립트를 실행하면 전체 스킬 요약표([docs/catalog.md](./docs/catalog.md))와 검색·필터가 가능한 HTML 프리뷰 갤러리([docs/index.html](./docs/index.html))가 자동으로 갱신됩니다.

```bash
python3 scripts/generate_catalog.py --skills-dir .agents/skills --out-dir docs
```

## 저장소 구조

```text
chris-skills/
├── README.md
├── docs/
│   ├── catalog.md
│   └── index.html
├── scripts/
│   └── generate_catalog.py
└── .agents/
    └── skills/
        └── <skill-name>/
            ├── README.md
            ├── SKILL.md
            ├── assets/
            ├── examples/
            ├── references/   # (선택)
            └── scripts/      # (선택)
```
