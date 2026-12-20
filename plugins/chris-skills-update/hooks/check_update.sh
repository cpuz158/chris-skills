#!/usr/bin/env bash
set -euo pipefail

# Drain hook stdin payload cleanly
cat >/dev/null 2>&1 || true

emit_empty() {
  printf '{}\n'
  exit 0
}

emit_message() {
  local msg="$1"
  if command -v python3 >/dev/null 2>&1; then
    python3 -c '
import json, sys
print(json.dumps({
    "injectSteps": [
        {"systemMessage": {"systemMessage": sys.argv[1]}}
    ]
}, ensure_ascii=False))
' "$msg"
  else
    local escaped
    escaped="${msg//\\/\\\\}"
    escaped="${escaped//\"/\\\"}"
    escaped="${escaped//$'\n'/\\n}"
    printf '{"injectSteps":[{"systemMessage":{"systemMessage":"%s"}}]}\n' "$escaped"
  fi
  exit 0
}

# Resolve repository root from the real script path (works through symlinks)
SCRIPT_PATH="$(readlink -f "$0" 2>/dev/null || printf '%s' "$0")"
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
REPO_ROOT="${CHRIS_SKILLS_REPO:-$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel 2>/dev/null || true)}"

if [ -z "$REPO_ROOT" ] || [ ! -d "$REPO_ROOT/.git" ]; then
  emit_empty
fi

BRANCH="$(git -C "$REPO_ROOT" symbolic-ref --quiet --short HEAD 2>/dev/null || true)"
if [ -z "$BRANCH" ]; then
  emit_empty
fi

LOCAL_HEAD="$(git -C "$REPO_ROOT" rev-parse HEAD 2>/dev/null || true)"
if [ -z "$LOCAL_HEAD" ]; then
  emit_empty
fi

REMOTE_NAME="origin"
REMOTE_REF="refs/heads/${BRANCH}"
UPSTREAM="$(git -C "$REPO_ROOT" rev-parse --abbrev-ref --symbolic-full-name '@{u}' 2>/dev/null || true)"
if [ -n "$UPSTREAM" ]; then
  REMOTE_NAME="${UPSTREAM%%/*}"
  REMOTE_REF="refs/heads/${UPSTREAM#*/}"
fi
REMOTE_BRANCH="${REMOTE_REF#refs/heads/}"

CACHE_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/chris-skills"
CACHE_FILE="${CACHE_DIR}/update-check"
TTL_SECONDS="${CHRIS_SKILLS_CHECK_TTL:-43200}"
NOW="$(date +%s)"

cached_ts=0
cached_status=""
cached_remote=""

if [ -f "$CACHE_FILE" ]; then
  read -r cached_ts cached_status cached_remote <"$CACHE_FILE" || true
  case "$cached_ts" in
    ''|*[!0-9]*) cached_ts=0 ;;
  esac
fi

REMOTE_HEAD=""
STATUS=""

if [ "$((NOW - cached_ts))" -lt "$TTL_SECONDS" ] && [ -n "$cached_status" ]; then
  STATUS="$cached_status"
  REMOTE_HEAD="$cached_remote"
else
  mkdir -p "$CACHE_DIR" 2>/dev/null || true
  LS_OUT=""
  if command -v timeout >/dev/null 2>&1; then
    LS_OUT="$(GIT_TERMINAL_PROMPT=0 timeout 3 git -C "$REPO_ROOT" \
      -c core.sshCommand="ssh -o BatchMode=yes -o ConnectTimeout=2" \
      ls-remote --exit-code "$REMOTE_NAME" "$REMOTE_REF" 2>/dev/null || true)"
  else
    LS_OUT="$(GIT_TERMINAL_PROMPT=0 git -C "$REPO_ROOT" \
      -c core.sshCommand="ssh -o BatchMode=yes -o ConnectTimeout=2" \
      ls-remote --exit-code "$REMOTE_NAME" "$REMOTE_REF" 2>/dev/null || true)"
  fi

  REMOTE_HEAD="$(printf '%s\n' "$LS_OUT" | awk 'NR==1 {print $1}')"
  if [ -z "$REMOTE_HEAD" ]; then
    STATUS="offline"
  elif [ "$REMOTE_HEAD" = "$LOCAL_HEAD" ]; then
    STATUS="up_to_date"
  elif git -C "$REPO_ROOT" merge-base --is-ancestor "$REMOTE_HEAD" "$LOCAL_HEAD" 2>/dev/null; then
    STATUS="ahead"
  else
    STATUS="update_available"
  fi

  printf '%s %s %s\n' "$NOW" "$STATUS" "${REMOTE_HEAD:-none}" >"$CACHE_FILE" 2>/dev/null || true
fi

if [ "$STATUS" != "update_available" ] || [ -z "$REMOTE_HEAD" ] || [ "$REMOTE_HEAD" = "none" ]; then
  emit_empty
fi

if [ "$REMOTE_HEAD" = "$LOCAL_HEAD" ]; then
  emit_empty
fi

if git -C "$REPO_ROOT" merge-base --is-ancestor "$REMOTE_HEAD" "$LOCAL_HEAD" 2>/dev/null; then
  emit_empty
fi

LOCAL_SHORT="${LOCAL_HEAD:0:7}"
REMOTE_SHORT="${REMOTE_HEAD:0:7}"
DIRTY_NOTE=""
if [ -n "$(git -C "$REPO_ROOT" status --porcelain 2>/dev/null || true)" ]; then
  DIRTY_NOTE=" (주의: 로컬에 커밋되지 않은 변경 사항이 있으므로 pull 전에 사용자에게 먼저 안내하세요.)"
fi

emit_message "[chris-skills 업데이트 알림] 로컬 저장소(${REPO_ROOT}, ${LOCAL_SHORT})보다 원격(${REMOTE_NAME}/${REMOTE_BRANCH}, ${REMOTE_SHORT})에 최신 버전이 있습니다. 현재 작업과 별도로 사용자에게 업데이트 여부를 ask_question으로 묻고, 수락하면 'git -C ${REPO_ROOT} pull --ff-only'로 동기화하세요.${DIRTY_NOTE}"
