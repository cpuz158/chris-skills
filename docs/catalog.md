# Skills Preview Catalog

Total skills: **2**

| Skill | Description | Size | Side Effects | Examples |
| :--- | :--- | :--- | :--- | :--- |
| `pastel-sketch-diagram` | Converts technical documents, notes, market analyses, architectures, workflows, or concepts into publicatio... | 127L (~2931 tok) | `subagent`, `interactive` | 3 files |
| `workspace-setup` | Initializes a conversation workspace by creating a `yyyy-mm-dd, <주제>` folder in the active workspace root, ... | 62L (~616 tok) | `shell`, `file-write`, `network/api` | 3 files |

## `pastel-sketch-diagram`

Converts technical documents, notes, market analyses, architectures, workflows, or concepts into publication-ready 16:9 hand-drawn colored-pencil and soft-pastel sketchnote infographics. Analyzes content structure, selects from 10 visual layout archetypes, asks the user to choose between Light and Dark paper grounds when unspecified, composes an open-ended color theme across any hue, harmony, or pigment richness, and generates clean diagrams with crisp icons and legible typography. Use whenever the user asks to draw, visualize, or illustrate a context as a pastel pencil sketch diagram or sketchnote infographic.

![pastel-sketch-diagram overview](../.agents/skills/pastel-sketch-diagram/assets/overview.jpg)

### Examples

- **input** (`input.md`, 0.3 KB)

```text
/pastel-sketch-diagram 우리 서비스 회원가입부터 결제까지의 4단계 흐름을 정리해 줘.

1. 소셜 가입 (3초 간편 인증)
2. 온보딩 설정 (관심 주제 3개 선택)
3. 장바구니 담기 (할인 쿠폰 자동 적용)
4. 원클릭 결제 (완료율 92%)

```

- **output** (`output-dark.jpg`, 604.1 KB)

  ![output-dark.jpg](../.agents/skills/pastel-sketch-diagram/examples/output-dark.jpg)

- **output** (`output-light.jpg`, 551.2 KB)

  ![output-light.jpg](../.agents/skills/pastel-sketch-diagram/examples/output-light.jpg)

## `workspace-setup`

Initializes a conversation workspace by creating a `yyyy-mm-dd, <주제>` folder in the active workspace root, renaming the conversation session title to match `yyyy-mm-dd, <주제>`, and creating and continuously updating a `context.md` file inside that folder to preserve conversation context. Use when explicitly invoked (e.g. `/workspace-setup`), when required by workspace rules, or when starting a structured session that needs a dated folder and `context.md`.

![workspace-setup overview](../.agents/skills/workspace-setup/assets/overview.jpg)

### Examples

- **input** (`input.txt`, 0.1 KB)

```text
/workspace-setup 오늘 블로그 글 초안 정리하자

```

- **output** (`output-context.md`, 0.6 KB)

```text
# 2026-12-14, 블로그 글 초안 정리

- **생성 일시**: 2026-12-14 00:40:05 +0900
- **주제**: 블로그 글 초안 정리
- **대화 ID**: `unknown`

## 목표 (Goal)

- (여기에 대화의 핵심 목표와 요구사항을 기록합니다.)

## 결정 사항 (Decisions)

- (확정된 방향, 규칙, 선택 사항을 기록합니다.)

## 진행 로그 (Progress Log)

- [2026-12-14 00:40:05 +0900] 세션 폴더 및 `context.md` 초기화

## 관련 파일 (Files & Artifacts)

- (생성/수정한 파일 경로를 기록합니다.)

## 다음 단계 (Next Steps)

- (남은 작업이나 후속 확인 사항을 기록합니다.)

```

- **output** (`output-stdout.txt`, 0.2 KB)

```text
SESSION_NAME=2026-12-14, 블로그 글 초안 정리
SESSION_DIR=<workspace>/2026-12-14, 블로그 글 초안 정리
CONTEXT_FILE=<workspace>/2026-12-14, 블로그 글 초안 정리/context.md (created)
TITLE_UPDATED=skipped(missing_env)

```
