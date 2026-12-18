# Skills Preview Catalog

Total skills: **2**

| Skill | Description | Size | Side Effects | Examples |
| :--- | :--- | :--- | :--- | :--- |
| `pastel-sketch-diagram` | Converts technical documents, notes, market analyses, architectures, workflows, or concepts into publicatio... | 138L (~3298 tok) | `subagent`, `network/api`, `interactive` | 3 files |
| `workspace-setup` | Initializes and maintains a structured conversation workspace by creating a `YYYY-MM/<날짜>, <주제>` folder (or... | 179L (~2626 tok) | `shell`, `file-write`, `network/api`, `interactive` | 3 files |

## `pastel-sketch-diagram`

Converts technical documents, notes, market analyses, architectures, workflows, or concepts into publication-ready 16:9 hand-drawn colored-pencil and soft-pastel sketchnote infographics. Analyzes content structure, selects from 10 visual layout archetypes, asks the user to choose Light vs. Dark paper grounds and label language (Korean, English, or Mixed Korean & English) when unspecified, composes an open-ended color theme across any hue, harmony, or pigment richness, and generates clean diagrams with crisp icons and legible typography. Use whenever the user asks to draw, visualize, or illustrate a context as a pastel pencil sketch diagram or sketchnote infographic.

![pastel-sketch-diagram overview](media/pastel-sketch-diagram/overview.jpg)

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

  ![output-dark.jpg](media/pastel-sketch-diagram/output-dark.jpg)

- **output** (`output-light.jpg`, 551.2 KB)

  ![output-light.jpg](media/pastel-sketch-diagram/output-light.jpg)

## `workspace-setup`

Initializes and maintains a structured conversation workspace by creating a `YYYY-MM/<날짜>, <주제>` folder (or `<대주제>/<날짜>, <주제>` when a major topic/category is specified) in the active workspace root, renaming the conversation session title to match, maintaining a structured `context.md` (with TL;DR summary and tags), merging similar sessions into the latest-dated session upon request, and cleaning (deleting) a session's folder and all its data on demand. Use when explicitly invoked (e.g. `/workspace-setup`), when required by workspace rules, or when merging or cleaning sessions.

![workspace-setup overview](media/workspace-setup/overview.jpg)

### Examples

- **input** (`input.txt`, 0.1 KB)

```text
/workspace-setup 오늘 블로그 글 초안 정리하자

```

- **output** (`output-context.md`, 0.8 KB)

```text
# 26-12-14, 블로그 글 초안 정리

- **생성 일시**: 2026-12-14 00:40:05 +0900
- **주제**: 블로그 글 초안 정리
- **태그**: #blog #writing
- **대화 ID**: `unknown`

## 핵심 요약 (TL;DR)

- (이 대화의 결론과 핵심 답변을 1~3줄로 요약합니다.)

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

- **output** (`output-stdout.txt`, 0.3 KB)

```text
SESSION_NAME=26-12-14, 블로그 글 초안 정리
DATE_FORMAT=yy-mm-dd
TITLE_NAME=26-12-14, 블로그 글 초안 정리
SESSION_DIR=<workspace>/2026-12/26-12-14, 블로그 글 초안 정리
CONTEXT_FILE=<workspace>/2026-12/26-12-14, 블로그 글 초안 정리/context.md (created)
TITLE_UPDATED=skipped(missing_env)

```
