#!/usr/bin/env bash
set -euo pipefail

# Usage: init_session.sh "<topic>" [--date YYYY-MM-DD] [--root /path/to/workspace]

TOPIC=""
DATE_STR="$(date +%Y-%m-%d)"
ROOT_DIR="$(pwd)"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --date)
      DATE_STR="$2"
      shift 2
      ;;
    --root)
      ROOT_DIR="$2"
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 \"<topic>\" [--date YYYY-MM-DD] [--root <dir>]"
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

if [[ -z "$TOPIC" ]]; then
  echo "Error: topic is required." >&2
  echo "Usage: $0 \"<topic>\" [--date YYYY-MM-DD] [--root <dir>]" >&2
  exit 1
fi

# Sanitize topic for safe filesystem folder name (replace unsafe chars with '-', trim spaces)
SAFE_TOPIC="$(python3 -c '
import re, sys
s = sys.argv[1].strip()
s = re.sub(r"[\\/:*?\"<>|]+", "-", s)
s = re.sub(r"\s+", " ", s).strip(" .-")
print(s or "untitled")
' "$TOPIC")"

SESSION_NAME="${DATE_STR}, ${SAFE_TOPIC}"
SESSION_DIR="${ROOT_DIR}/${SESSION_NAME}"
CONTEXT_FILE="${SESSION_DIR}/context.md"
NOW_ISO="$(date +"%Y-%m-%d %H:%M:%S %z")"
CONV_ID="${ANTIGRAVITY_CONVERSATION_ID:-}"

mkdir -p "$SESSION_DIR"

if [[ ! -f "$CONTEXT_FILE" ]]; then
  cat > "$CONTEXT_FILE" <<EOF
# ${SESSION_NAME}

- **생성 일시**: ${NOW_ISO}
- **주제**: ${SAFE_TOPIC}
- **대화 ID**: \`${CONV_ID:-unknown}\`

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

TITLE_STATUS="skipped"
if [[ -n "${ANTIGRAVITY_LS_ADDRESS:-}" && -n "${ANTIGRAVITY_CSRF_TOKEN:-}" && -n "${CONV_ID}" ]]; then
  PAYLOAD="$(python3 -c '
import json, sys
print(json.dumps({
    "conversationId": sys.argv[1],
    "annotations": {"title": sys.argv[2]}
}, ensure_ascii=False))
' "$CONV_ID" "$SESSION_NAME")"

  HTTP_CODE="$(curl -sS -o /tmp/ws_setup_resp.json -w "%{http_code}" -X POST \
    "http://${ANTIGRAVITY_LS_ADDRESS}/product.v1.ConversationService/UpdateConversation" \
    -H "Content-Type: application/json" \
    -H "Connect-Protocol-Version: 1" \
    -H "x-antigravity-csrf-token: ${ANTIGRAVITY_CSRF_TOKEN}" \
    -d "$PAYLOAD" || true)"

  if [[ "$HTTP_CODE" == "200" ]]; then
    TITLE_STATUS="ok"
  else
    TITLE_STATUS="failed(http=${HTTP_CODE})"
    echo "Warning: failed to update conversation title (HTTP ${HTTP_CODE}):" >&2
    cat /tmp/ws_setup_resp.json >&2 || true
  fi
  rm -f /tmp/ws_setup_resp.json
else
  TITLE_STATUS="skipped(missing_env)"
fi

echo "SESSION_NAME=${SESSION_NAME}"
echo "SESSION_DIR=${SESSION_DIR}"
echo "CONTEXT_FILE=${CONTEXT_FILE} (${CONTEXT_STATUS})"
echo "TITLE_UPDATED=${TITLE_STATUS}"
