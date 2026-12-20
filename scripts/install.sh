#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f "$0" 2>/dev/null || printf '%s' "$0")"
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_SRC="${REPO_ROOT}/.agents/skills"
UPDATE_PLUGIN_SRC="${REPO_ROOT}/plugins/chris-skills-update"

MODE="copy"
AUTO_UPDATE=0
FORCE=0
DRY_RUN=0
TARGET_DIR="${HOME}/.gemini/config/skills"
PLUGINS_DIR="${HOME}/.gemini/config/plugins"
SELECTED_SKILLS=()

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Install skills from .agents/skills/ into Antigravity's skills directory.

Options:
  --copy               Copy skill folders (default)
  --symlink            Create symbolic links to this repository instead of copying
  --auto-update        Also link plugins/chris-skills-update (SessionStart update check)
  --target <dir>       Target skills directory (default: ~/.gemini/config/skills)
  --plugins-dir <dir>  Target plugins directory for --auto-update (default: ~/.gemini/config/plugins)
  --skill <name>       Install only the named skill (repeatable)
  --force              Replace existing non-symlink directories at the destination
  --dry-run            Show what would be done without modifying files
  -h, --help           Show this help message
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --copy) MODE="copy"; shift ;;
    --symlink) MODE="symlink"; shift ;;
    --auto-update) AUTO_UPDATE=1; shift ;;
    --force) FORCE=1; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    --target)
      [ "$#" -ge 2 ] || { echo "Error: --target requires a directory" >&2; exit 1; }
      TARGET_DIR="$2"; shift 2 ;;
    --plugins-dir)
      [ "$#" -ge 2 ] || { echo "Error: --plugins-dir requires a directory" >&2; exit 1; }
      PLUGINS_DIR="$2"; shift 2 ;;
    --skill)
      [ "$#" -ge 2 ] || { echo "Error: --skill requires a skill name" >&2; exit 1; }
      SELECTED_SKILLS+=("$2"); shift 2 ;;
    -h|--help)
      usage; exit 0 ;;
    *)
      echo "Error: Unknown option: $1" >&2
      usage >&2
      exit 1 ;;
  esac
done

if [ ! -d "$SKILLS_SRC" ]; then
  echo "Error: Skills directory not found: $SKILLS_SRC" >&2
  exit 1
fi

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

install_entry() {
  local src="$1"
  local dst="$2"
  local mode="$3"
  local label="$4"

  if [ -e "$dst" ] && [ ! -L "$dst" ]; then
    if [ "$FORCE" -ne 1 ]; then
      echo "Skipped ${label}: ${dst} already exists (use --force to replace)"
      return 0
    fi
    run_cmd rm -rf "$dst"
  fi

  if [ "$mode" = "symlink" ]; then
    run_cmd ln -sfn "$src" "$dst"
    echo "Linked ${label} -> ${dst}"
  else
    if [ -L "$dst" ]; then
      run_cmd rm -f "$dst"
    elif [ -d "$dst" ]; then
      run_cmd rm -rf "$dst"
    fi
    run_cmd cp -R "$src" "$dst"
    echo "Copied ${label} -> ${dst}"
  fi
}

if [ "${#SELECTED_SKILLS[@]}" -eq 0 ]; then
  for dir in "${SKILLS_SRC}"/*/; do
    [ -d "$dir" ] || continue
    [ -f "${dir}SKILL.md" ] || continue
    SELECTED_SKILLS+=("$(basename "$dir")")
  done
fi

if [ "${#SELECTED_SKILLS[@]}" -eq 0 ]; then
  echo "No skills found to install." >&2
  exit 1
fi

run_cmd mkdir -p "$TARGET_DIR"

for skill in "${SELECTED_SKILLS[@]}"; do
  src="${SKILLS_SRC}/${skill}"
  if [ ! -f "${src}/SKILL.md" ]; then
    echo "Error: Skill not found (missing SKILL.md): ${skill}" >&2
    exit 1
  fi
  install_entry "$src" "${TARGET_DIR}/${skill}" "$MODE" "skill/${skill}"
done

if [ "$AUTO_UPDATE" -eq 1 ]; then
  if [ ! -d "$UPDATE_PLUGIN_SRC" ]; then
    echo "Error: Update plugin not found: $UPDATE_PLUGIN_SRC" >&2
    exit 1
  fi
  run_cmd mkdir -p "$PLUGINS_DIR"
  # Always symlink so check_update.sh can resolve this Git repository root
  install_entry "$UPDATE_PLUGIN_SRC" "${PLUGINS_DIR}/chris-skills-update" "symlink" "plugin/chris-skills-update"
fi
