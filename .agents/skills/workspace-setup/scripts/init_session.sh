#!/usr/bin/env bash
set -euo pipefail

# Usage: init_session.sh "<topic>" [--title-only] [--category "<major-topic>"] [--date YYYY-MM-DD] [--date-format <preset>] [--root /path/to/workspace] [--tags "tag1,tag2"]
#        init_session.sh --detect [--root /path/to/workspace]
#        [--sessions | --no-sessions] [--gitignore | --git-exclude]   (store sessions under .sessions/ and add to .gitignore by default)

TOPIC=""
CATEGORY=""
DATE_STR="$(date +%Y-%m-%d)"
DATE_FORMAT="yy-mm-dd"
ROOT_DIR="$(pwd)"
TAGS_RAW=""
TITLE_ONLY=false
DETECT_ONLY=false
SESSIONS_MODE="auto"   # auto | on | off
IGNORE_VIA="gitignore" # gitignore (.gitignore) | exclude (.git/info/exclude)

print_presets() {
  cat <<'EOF'
Available --date-format presets (example for 2026-12-17):
  yy-mm-dd     26-12-17     (default) Short sortable date
  yyyy-mm-dd   2026-12-17   Full ISO 8601 date
  yymmdd       261217       Compact 6-digit date
  yyyymmdd     20261217     Compact 8-digit date
  mm-dd        12-17        Month-day only
  yy.mm.dd     26.12.17     Short dot-separated date
  yyyy.mm.dd   2026.12.17   Full dot-separated date
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --title-only)
      TITLE_ONLY=true
      shift
      ;;
    --detect)
      DETECT_ONLY=true
      shift
      ;;
    --sessions)
      SESSIONS_MODE="on"
      shift
      ;;
    --no-sessions)
      SESSIONS_MODE="off"
      shift
      ;;
    --gitignore)
      IGNORE_VIA="gitignore"
      shift
      ;;
    --git-exclude)
      IGNORE_VIA="exclude"
      shift
      ;;
    --category|--group)
      CATEGORY="$2"
      shift 2
      ;;
    --date)
      DATE_STR="$2"
      shift 2
      ;;
    --date-format)
      DATE_FORMAT="$2"
      shift 2
      ;;
    --list-date-formats)
      print_presets
      exit 0
      ;;
    --root)
      ROOT_DIR="$2"
      shift 2
      ;;
    --tags)
      TAGS_RAW="$2"
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 \"<topic>\" [--title-only] [--category \"<major-topic>\"] [--date YYYY-MM-DD] [--date-format <preset>] [--root <dir>] [--tags \"tag1,tag2\"] [--sessions|--no-sessions] [--gitignore|--git-exclude]"
      echo "       $0 --detect [--root <dir>]"
      echo ""
      print_presets
      exit 0
      ;;
    *)
      if [[ -z "$TOPIC" ]]; then
        TOPIC="$1"
      else
        TOPIC="${TOPIC} $1"
      fi
      shift
      ;;
  esac
done

# ---------------------------------------------------------------------------
# Project detection (source-code workspace vs. plain workspace)
# ---------------------------------------------------------------------------
detect_project() {
  local root="$1" evidence=() marker src_count

  PROJECT_KIND="plain"
  GIT_REPO="no"
  if git -C "$root" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    GIT_REPO="yes"
  fi

  for marker in package.json pyproject.toml setup.py requirements.txt go.mod Cargo.toml pom.xml \
                build.gradle build.gradle.kts Gemfile composer.json CMakeLists.txt Makefile \
                deno.json pubspec.yaml mix.exs tsconfig.json; do
    [[ -e "${root}/${marker}" ]] && evidence+=("${marker}")
  done
  if compgen -G "${root}/*.sln" >/dev/null || compgen -G "${root}/*.csproj" >/dev/null; then
    evidence+=("*.sln/*.csproj")
  fi

  src_count="$(find "$root" -maxdepth 3 \
    \( -name node_modules -o -name .git -o -name .sessions -o -name .venv -o -name venv -o -name dist -o -name build \) -prune -o \
    -type f \( -name '*.py' -o -name '*.js' -o -name '*.mjs' -o -name '*.ts' -o -name '*.tsx' -o -name '*.jsx' \
      -o -name '*.go' -o -name '*.rs' -o -name '*.java' -o -name '*.kt' -o -name '*.c' -o -name '*.cc' \
      -o -name '*.cpp' -o -name '*.h' -o -name '*.hpp' -o -name '*.cs' -o -name '*.rb' -o -name '*.php' \
      -o -name '*.swift' -o -name '*.dart' \) -print 2>/dev/null | wc -l | tr -d ' ')"
  if [[ "${src_count:-0}" -ge 3 ]]; then
    evidence+=("source-files=${src_count}")
  fi

  if [[ ${#evidence[@]} -gt 0 ]]; then
    PROJECT_KIND="source"
  fi
  PROJECT_EVIDENCE="$(IFS=,; echo "${evidence[*]:-}")"

  # Setup is "initial" when this workspace has no workspace-setup session yet.
  SETUP_STATE="initial"
  if [[ -d "${root}/.sessions" ]]; then
    SETUP_STATE="existing"
  else
    local found
    found="$(find "$root" -maxdepth 3 \( -name node_modules -o -name .git \) -prune -o \
      -type f -name context.md -print0 2>/dev/null \
      | xargs -0 -r grep -l -F '**대화 ID**' 2>/dev/null || true)"
    [[ -n "$found" ]] && SETUP_STATE="existing"
  fi

  SESSIONS_DIR_EXISTS="no"
  [[ -d "${root}/.sessions" ]] && SESSIONS_DIR_EXISTS="yes"

  NEEDS_STORAGE_DECISION="no"
  if [[ "$SETUP_STATE" == "initial" && "$PROJECT_KIND" == "source" ]]; then
    NEEDS_STORAGE_DECISION="yes"
  fi
}

append_ignore_line() {
  local file="$1" line="$2"
  touch "$file"
  grep -qxF "$line" "$file" && return 0
  if [[ -s "$file" && -n "$(tail -c 1 "$file" 2>/dev/null || true)" ]]; then
    printf '\n' >> "$file"
  fi
  printf '%s\n' "$line" >> "$file"
}

ensure_git_ignored() {
  local root="$1"
  GIT_IGNORE_STATUS="not-a-git-repo"
  git -C "$root" rev-parse --is-inside-work-tree >/dev/null 2>&1 || return 0

  if git -C "$root" check-ignore -q ".sessions/x" 2>/dev/null; then
    GIT_IGNORE_STATUS="already-ignored"
    return 0
  fi

  if [[ "$IGNORE_VIA" == "gitignore" ]]; then
    append_ignore_line "${root}/.gitignore" ".sessions/"
    GIT_IGNORE_STATUS="added(.gitignore)"
  else
    local ex
    ex="$(cd "$root" && git rev-parse --git-path info/exclude)"
    [[ "$ex" == /* ]] || ex="${root}/${ex}"
    mkdir -p "$(dirname "$ex")"
    append_ignore_line "$ex" ".sessions/"
    GIT_IGNORE_STATUS="added(.git/info/exclude)"
  fi
}

if [[ "$DETECT_ONLY" == "true" ]]; then
  detect_project "$ROOT_DIR"
  echo "ROOT=${ROOT_DIR}"
  echo "PROJECT_KIND=${PROJECT_KIND}"
  echo "PROJECT_EVIDENCE=${PROJECT_EVIDENCE:-none}"
  echo "GIT_REPO=${GIT_REPO}"
  echo "SETUP_STATE=${SETUP_STATE}"
  echo "SESSIONS_DIR_EXISTS=${SESSIONS_DIR_EXISTS}"
  echo "NEEDS_STORAGE_DECISION=${NEEDS_STORAGE_DECISION}"
  exit 0
fi

if [[ -z "$TOPIC" ]]; then
  echo "Error: topic is required." >&2
  echo "Usage: $0 \"<topic>\" [--title-only] [--category \"<major-topic>\"] [--date YYYY-MM-DD] [--date-format <preset>] [--root <dir>] [--tags \"tag1,tag2\"] [--sessions|--no-sessions] [--gitignore|--git-exclude]" >&2
  exit 1
fi

if [[ ! "$DATE_STR" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]; then
  echo "Error: --date must be in YYYY-MM-DD format (got: ${DATE_STR})." >&2
  exit 1
fi

YYYY="${DATE_STR:0:4}"
YY="${DATE_STR:2:2}"
MM="${DATE_STR:5:2}"
DD="${DATE_STR:8:2}"
MONTH_STR="${YYYY}-${MM}"

case "${DATE_FORMAT,,}" in
  yy-mm-dd)   FORMATTED_DATE="${YY}-${MM}-${DD}" ;;
  yyyy-mm-dd) FORMATTED_DATE="${YYYY}-${MM}-${DD}" ;;
  yymmdd)     FORMATTED_DATE="${YY}${MM}${DD}" ;;
  yyyymmdd)   FORMATTED_DATE="${YYYY}${MM}${DD}" ;;
  mm-dd)      FORMATTED_DATE="${MM}-${DD}" ;;
  yy.mm.dd)   FORMATTED_DATE="${YY}.${MM}.${DD}" ;;
  yyyy.mm.dd) FORMATTED_DATE="${YYYY}.${MM}.${DD}" ;;
  *)
    echo "Error: unsupported --date-format '${DATE_FORMAT}'." >&2
    print_presets >&2
    exit 1
    ;;
esac

sanitize_name() {
  python3 -c '
import re, sys
s = sys.argv[1].strip()
s = re.sub(r"[\\/:*?\"<>|]+", "-", s)
s = re.sub(r"\s+", " ", s).strip(" .-")
print(s or "untitled")
' "$1"
}

SAFE_TOPIC="$(sanitize_name "$TOPIC")"
SAFE_CATEGORY=""
if [[ -n "$CATEGORY" ]]; then
  SAFE_CATEGORY="$(sanitize_name "$CATEGORY")"
fi

# Format tags as space-separated #hashtags
TAGS_FORMATTED="$(python3 -c '
import re, sys
raw = sys.argv[1].strip()
if not raw:
    print("")
    raise SystemExit(0)
parts = [p.strip().lstrip("#") for p in re.split(r"[\s,]+", raw) if p.strip().lstrip("#")]
seen = []
for p in parts:
    low = p.lower()
    if low not in seen:
        seen.append(low)
print(" ".join(f"#{t}" for t in seen))
' "$TAGS_RAW")"

SESSION_NAME="${FORMATTED_DATE}, ${SAFE_TOPIC}"
TITLE_NAME="${FORMATTED_DATE}, ${SAFE_TOPIC}"

# Session storage: ".sessions/" (kept out of Git) or the workspace root.
# auto = use ".sessions/" only when it already exists; --sessions/--no-sessions override.
USE_SESSIONS=false
case "$SESSIONS_MODE" in
  on)   USE_SESSIONS=true ;;
  off)  USE_SESSIONS=false ;;
  auto) [[ -d "${ROOT_DIR}/.sessions" ]] && USE_SESSIONS=true ;;
esac

BASE_DIR="$ROOT_DIR"
GIT_IGNORE_STATUS="skipped"
if [[ "$USE_SESSIONS" == "true" && "$TITLE_ONLY" == "false" ]]; then
  BASE_DIR="${ROOT_DIR}/.sessions"
  mkdir -p "$BASE_DIR"
  ensure_git_ignored "$ROOT_DIR"
fi

if [[ -n "$SAFE_CATEGORY" ]]; then
  SESSION_DIR="${BASE_DIR}/${SAFE_CATEGORY}/${SESSION_NAME}"
else
  SESSION_DIR="${BASE_DIR}/${MONTH_STR}/${SESSION_NAME}"
fi

CONTEXT_FILE="${SESSION_DIR}/context.md"
NOW_ISO="$(date +"%Y-%m-%d %H:%M:%S %z")"
CONV_ID="${ANTIGRAVITY_CONVERSATION_ID:-}"

if [[ "$TITLE_ONLY" == "false" ]]; then
  mkdir -p "$SESSION_DIR"

  if [[ ! -f "$CONTEXT_FILE" ]]; then
    TAGS_LINE="${TAGS_FORMATTED:-(예: #주제 #키워드)}"
    CATEGORY_META=""
    if [[ -n "$SAFE_CATEGORY" ]]; then
      CATEGORY_META="- **대주제**: ${SAFE_CATEGORY}
"
    fi
    cat > "$CONTEXT_FILE" <<EOF
# ${SESSION_NAME}

- **생성 일시**: ${NOW_ISO}
${CATEGORY_META}- **주제**: ${SAFE_TOPIC}
- **태그**: ${TAGS_LINE}
- **대화 ID**: \`${CONV_ID:-unknown}\`

## 핵심 요약 (TL;DR)

- (이 대화의 결론과 핵심 답변을 1~3줄로 요약합니다.)

## 목표 (Goal)

- (여기에 대화의 핵심 목표와 요구사항을 기록합니다.)

## 결정 사항 (Decisions)

- (확정된 방향, 규칙, 선택 사항을 기록합니다.)

## 진행 로그 (Progress Log)

- [${NOW_ISO}] 세션 폴더 및 \`context.md\` 초기화

## 관련 파일 (Files & Artifacts)

- (생성/수정한 파일 경로를 기록합니다.)

## 다음 단계 (Next Steps)

- (남은 작업이나 후속 확인 사항을 기록합니다.)
EOF
    CONTEXT_STATUS="created"
  else
    CONTEXT_STATUS="exists"
  fi
else
  CONTEXT_STATUS="skipped(title-only)"
fi

TITLE_STATUS="skipped"
if [[ -n "${ANTIGRAVITY_LS_ADDRESS:-}" && -n "${ANTIGRAVITY_CSRF_TOKEN:-}" && -n "${CONV_ID}" ]]; then
  PAYLOAD="$(python3 -c '
import json, sys
print(json.dumps({
    "conversationId": sys.argv[1],
    "annotations": {"title": sys.argv[2]}
}, ensure_ascii=True))  # Pure ASCII (\uXXXX) prevents Windows curl argv encoding loss
' "$CONV_ID" "$TITLE_NAME")"

  RESP_FILE="$(mktemp)"
  CURL_META="$(curl -sS -o "$RESP_FILE" -w "%{http_code}\n%{content_type}" -X POST \
    "http://${ANTIGRAVITY_LS_ADDRESS}/product.v1.ConversationService/UpdateConversation" \
    -H "Content-Type: application/json" \
    -H "Connect-Protocol-Version: 1" \
    -H "x-antigravity-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
    -d "$PAYLOAD" || true)"
  HTTP_CODE="$(printf '%s\n' "$CURL_META" | sed -n '1p')"
  CONTENT_TYPE="$(printf '%s\n' "$CURL_META" | sed -n '2p' | tr -d '\r')"

  if [[ "$HTTP_CODE" == "200" && "${CONTENT_TYPE,,}" == application/json* ]]; then
    TITLE_STATUS="ok"
  else
    TITLE_STATUS="failed(http=${HTTP_CODE:-0},content_type=${CONTENT_TYPE:-none})"
    echo "Warning: failed to update conversation title (HTTP ${HTTP_CODE:-0}, Content-Type: ${CONTENT_TYPE:-none}):" >&2
    cat "$RESP_FILE" >&2 || true
  fi
  rm -f "$RESP_FILE"
else
  TITLE_STATUS="skipped(missing_env)"
fi

echo "SESSION_NAME=${SESSION_NAME}"
if [[ "$TITLE_ONLY" == "true" ]]; then
  echo "MODE=title-only"
fi
if [[ -n "$SAFE_CATEGORY" ]]; then
  echo "CATEGORY=${SAFE_CATEGORY}"
fi
echo "DATE_FORMAT=${DATE_FORMAT,,}"
echo "TITLE_NAME=${TITLE_NAME}"
if [[ "$TITLE_ONLY" == "true" ]]; then
  echo "SESSION_DIR=skipped(title-only)"
  echo "CONTEXT_FILE=skipped(title-only)"
else
  echo "SESSION_DIR=${SESSION_DIR}"
  echo "CONTEXT_FILE=${CONTEXT_FILE} (${CONTEXT_STATUS})"
fi
if [[ "$TITLE_ONLY" == "false" ]]; then
  if [[ "$USE_SESSIONS" == "true" ]]; then
    echo "STORAGE=sessions"
    echo "GIT_IGNORE=${GIT_IGNORE_STATUS}"
  else
    echo "STORAGE=root"
  fi
fi
echo "TITLE_UPDATED=${TITLE_STATUS}"
