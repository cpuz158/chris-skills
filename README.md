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

### 빠른 설치 (`scripts/install.sh`)

원하는 위치에 저장소를 받은 뒤 설치 스크립트를 실행하면 `.agents/skills/` 아래의 스킬을 설치할 수 있습니다.

```bash
git clone https://github.com/cpuz158/chris-skills.git
cd chris-skills

# 기본: ~/.gemini/config/skills/ 에 복사 설치
./scripts/install.sh

# 개발·동기화용: 심볼릭 링크로 연결 (git pull만으로 즉시 반영)
./scripts/install.sh --symlink

# 선택: 새 대화 시작 시 원격 최신 버전 여부를 확인하는 SessionStart 훅까지 연결
./scripts/install.sh --symlink --auto-update
```

주요 옵션:
- `--target <경로>`: 설치 위치를 바꿉니다(예: 특정 프로젝트만 쓰려면 `--target /path/to/project/.agents/skills`).
- `--skill <이름>`: 원하는 스킬만 골라 설치합니다(여러 번 지정 가능).
- `--force`: 대상 경로에 같은 이름의 일반 폴더가 이미 있을 때 교체합니다.
- `--dry-run`: 실제 변경 없이 실행될 작업만 미리 확인합니다.

### 수동으로 설치하기

- **특정 프로젝트에서만 사용하기**: 원하는 스킬 폴더를 `<프로젝트>/.agents/skills/` 아래에 복사하거나 링크합니다.
- **전역으로 직접 링크하기** (저장소를 수정하며 관리할 때): 클론한 저장소 폴더에서 실행합니다.

```bash
REPO_DIR="$(pwd)"
mkdir -p ~/.gemini/config/skills

for skill in "$REPO_DIR"/.agents/skills/*/; do
  ln -sfn "$skill" ~/.gemini/config/skills/"$(basename "$skill")"
done
```

### 새 대화 시작 시 업데이트 자동 확인 (`SessionStart` 훅)

`./scripts/install.sh --auto-update`를 실행하거나 `plugins/chris-skills-update/`를 전역 플러그인 폴더에 심볼릭 링크로 연결하면, 새 대화가 시작될 때 캐시(기본 12시간 TTL) 기반으로 원격 `origin`의 최신 커밋 여부를 확인하고 업데이트가 있을 때 사용자에게 물어봅니다.

```bash
ln -sfn "$(pwd)/plugins/chris-skills-update" ~/.gemini/config/plugins/chris-skills-update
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
│   ├── generate_catalog.py
│   └── install.sh
├── plugins/
│   └── chris-skills-update/
│       ├── hooks.json
│       ├── plugin.json
│       └── hooks/
│           └── check_update.sh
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
