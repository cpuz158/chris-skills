#!/usr/bin/env bash
set -euo pipefail

# Usage: init_session.sh "<topic>" [--title-only] [--category "<major-topic>"] [--date YYYY-MM-DD] [--date-format <preset>] [--root /path/to/workspace] [--tags "tag1,tag2"]

TOPIC=""
CATEGORY=""
DATE_STR="$(date +%Y-%m-%d)"
DATE_FORMAT="yy-mm-dd"
ROOT_DIR="$(pwd)"
TAGS_RAW=""
TITLE_ONLY=false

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
      echo "Usage: $0 \"<topic>\" [--title-only] [--category \"<major-topic>\"] [--date YYYY-MM-DD] [--date-format <preset>] [--root <dir>] [--tags \"tag1,tag2\"]"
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

if [[ -z "$TOPIC" ]]; then
  echo "Error: topic is required." >&2
  echo "Usage: $0 \"<topic>\" [--category \"<major-topic>\"] [--date YYYY-MM-DD] [--date-format <preset>] [--root <dir>] [--tags \"tag1,tag2\"]" >&2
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

if [[ -n "$SAFE_CATEGORY" ]]; then
  SESSION_DIR="${ROOT_DIR}/${SAFE_CATEGORY}/${SESSION_NAME}"
else
  SESSION_DIR="${ROOT_DIR}/${MONTH_STR}/${SESSION_NAME}"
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
}, ensure_ascii=False))
' "$CONV_ID" "$TITLE_NAME")"

  CURL_META="$(curl -sS -o /tmp/ws_setup_resp.json -w "%{http_code}\n%{content_type}" -X POST \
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
    cat /tmp/ws_setup_resp.json >&2 || true
  fi
  rm -f /tmp/ws_setup_resp.json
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
echo "TITLE_UPDATED=${TITLE_STATUS}"
