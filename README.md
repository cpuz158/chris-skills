# chris-skills

Antigravity에서 반복 작업을 자동화하고 문서나 아이디어를 시각화하기 위해 직접 만들고 관리하는 커스텀 스킬 저장소입니다. 모든 스킬은 `.agents/skills/` 아래에 모여 있으며, 각 폴더 안의 `README.md`에서 쉬운 설명과 사용 예시를 볼 수 있습니다.

## 포함된 스킬 한눈에 보기

| 스킬 이름 | 한 줄 소개 | 상세 설명 | 스킬 지침 |
| :--- | :--- | :--- | :--- |
| `workspace-setup` | 새 대화를 시작할 때마다 날짜별 폴더, `context.md`, 대화 제목을 자동으로 맞춰 줍니다. | [README.md](./.agents/skills/workspace-setup/README.md) | [SKILL.md](./.agents/skills/workspace-setup/SKILL.md) |
| `pastel-sketch-diagram` | 긴 글과 구조를 10가지 레이아웃과 자유 색상 테마의 16:9 손그림 인포그래픽으로 그려 줍니다. | [README.md](./.agents/skills/pastel-sketch-diagram/README.md) | [SKILL.md](./.agents/skills/pastel-sketch-diagram/SKILL.md) |

## 스킬별 소개

### 1. workspace-setup

새 대화를 열 때마다 `YYYY-MM-DD, <주제>` 폴더를 만들고, 작업 맥락을 적어 두는 `context.md` 파일과 대화 세션 제목을 자동으로 통일하는 정리 스킬입니다. 대화가 길어지거나 많아져도 예전 작업 파일과 결정 사항을 바로 찾을 수 있습니다.

- 자세한 사용법과 옵션: [workspace-setup 상세 설명](./.agents/skills/workspace-setup/README.md)

![workspace-setup 스킬 개요](./.agents/skills/workspace-setup/assets/overview.jpg)

### 2. pastel-sketch-diagram

복잡한 문서, 회의 메모, 아키텍처, 워크플로를 색연필과 분필 파스텔 손그림 인포그래픽 한 장으로 변환하는 시각화 스킬입니다. 미지정 시 배경 모드(라이트·다크)와 텍스트 라벨 언어(한글·영어·한영 혼용)를 먼저 선택받고, 내용에 맞는 10가지 레이아웃과 자유 3축 색상 테마를 조합한 뒤 오탈자와 화살표 방향까지 직접 검수합니다.

- 자세한 레이아웃, 색상 옵션, 프롬프트 예시: [pastel-sketch-diagram 상세 설명](./.agents/skills/pastel-sketch-diagram/README.md)

![pastel-sketch-diagram 스킬 개요](./.agents/skills/pastel-sketch-diagram/assets/overview.jpg)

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
        ├── pastel-sketch-diagram/
        │   ├── README.md
        │   ├── SKILL.md
        │   ├── assets/
        │   │   └── overview.jpg
        │   ├── examples/
        │   │   ├── input.md
        │   │   ├── output-light.jpg
        │   │   └── output-dark.jpg
        │   └── references/
        │       ├── layouts.md
        │       └── style-guide.md
        └── workspace-setup/
            ├── README.md
            ├── SKILL.md
            ├── assets/
            │   └── overview.jpg
            ├── examples/
            │   ├── input.txt
            │   ├── output-context.md
            │   └── output-stdout.txt
            └── scripts/
                └── init_session.sh
```
