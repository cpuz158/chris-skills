#!/usr/bin/env python3
"""Clean (permanently delete) workspace-setup session folder(s) and all their data.

Designed so that after running `clean`, the user only needs to delete the
conversation session in the Antigravity UI to leave zero trace behind.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import List, Tuple

CONV_ID_RE = re.compile(r"^\s*-\s*\*\*대화 ID\*\*:\s*`([^`]+)`", re.MULTILINE)


def extract_conv_id(ctx_path: Path) -> str:
    if not ctx_path.is_file():
        return ""
    m = CONV_ID_RE.search(ctx_path.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return ""
    val = m.group(1).strip()
    return "" if val in ("", "unknown") else val


def dir_stats(path: Path) -> Tuple[int, int]:
    file_count = 0
    total_bytes = 0
    for p in path.rglob("*"):
        if p.is_file() or p.is_symlink():
            file_count += 1
            try:
                if not p.is_symlink():
                    total_bytes += p.stat().st_size
            except OSError:
                pass
    return file_count, total_bytes


def find_by_conv_id(root: Path, conv_id: str) -> List[Path]:
    matches: List[Path] = []
    for depth_glob in ("*/context.md", "*/*/context.md"):
        for ctx in sorted(root.glob(depth_glob)):
            if extract_conv_id(ctx) == conv_id:
                parent = ctx.parent.resolve()
                if parent not in matches:
                    matches.append(parent)
    return matches


def call_delete_conversation(conv_id: str) -> Tuple[bool, str]:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "")
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    if not addr or not csrf:
        return False, "missing_env"
    url = f"http://{addr}/product.v1.ConversationService/DeleteConversation"
    req = urllib.request.Request(
        url,
        data=json.dumps({"conversationId": conv_id}, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            ct = (resp.headers.get("Content-Type") or "").strip()
            ok = resp.status == 200 and ct.lower().startswith("application/json")
            return ok, f"http={resp.status},content_type={ct or 'none'}"
    except urllib.error.HTTPError as e:
        return False, f"http={e.code}"
    except Exception as e:
        return False, str(e)


def is_safe_session_dir(target: Path, root: Path, force: bool) -> Tuple[bool, str]:
    resolved = target.resolve()
    root_resolved = root.resolve()
    home_resolved = Path.home().resolve()
    if resolved in (Path("/"), home_resolved, root_resolved):
        return False, f"refusing to delete protected directory: {resolved}"
    if not resolved.is_dir():
        return False, f"directory not found: {resolved}"
    if not force and not (resolved / "context.md").is_file():
        return False, f"missing context.md (not a workspace-setup session dir; use --force to override): {resolved}"
    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Delete workspace-setup session folder(s) and all files inside them."
    )
    parser.add_argument(
        "sessions",
        nargs="*",
        help="Session directory path(s) to delete. Omit and pass --current to clean the active conversation's folder.",
    )
    parser.add_argument(
        "--current",
        action="store_true",
        help="Automatically locate and clean the session folder for $ANTIGRAVITY_CONVERSATION_ID.",
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Workspace root directory (used with --current and empty-parent pruning; default: cwd).",
    )
    parser.add_argument(
        "--delete-conversations",
        action="store_true",
        help="Also delete non-current Antigravity conversations matching the cleaned folders.",
    )
    parser.add_argument(
        "--no-prune-parent",
        action="store_true",
        help="Do not remove empty parent category/month folder after deleting session folder.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow deleting a target directory even if context.md is absent.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview what would be deleted without removing any files.",
    )
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    current_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")

    targets: List[Path] = []
    if args.current or not args.sessions:
        if not current_conv_id:
            print("Error: --current requires ANTIGRAVITY_CONVERSATION_ID environment variable.", file=sys.stderr)
            return 1
        targets = find_by_conv_id(root, current_conv_id)
        if not targets:
            print(f"Error: no session folder found under {root} for conversation {current_conv_id}", file=sys.stderr)
            return 1
    else:
        for raw in args.sessions:
            p = Path(raw).expanduser().resolve()
            if p not in targets:
                targets.append(p)

    # Validate all targets before deleting anything
    for t in targets:
        ok, err = is_safe_session_dir(t, root, args.force)
        if not ok:
            print(f"Error: {err}", file=sys.stderr)
            return 1

    total_files = 0
    total_bytes = 0
    cleaned_dirs: List[str] = []
    pruned_parents: List[str] = []
    deleted_convs: List[str] = []
    skipped_convs: List[str] = []

    for t in targets:
        files, nbytes = dir_stats(t)
        conv_id = extract_conv_id(t / "context.md")
        total_files += files
        total_bytes += nbytes

        if args.dry_run:
            print(f"[DRY-RUN] CLEAN_DIR={t} (files={files}, bytes={nbytes}, conv_id={conv_id or 'unknown'})")
            continue

        parent = t.parent
        shutil.rmtree(t)
        cleaned_dirs.append(str(t))

        # Prune empty month/category parent folder if it sits directly under root
        if not args.no_prune_parent and parent != root and parent.parent == root:
            try:
                if parent.is_dir() and not any(parent.iterdir()):
                    parent.rmdir()
                    pruned_parents.append(str(parent))
            except OSError:
                pass

        if args.delete_conversations and conv_id:
            if current_conv_id and conv_id == current_conv_id:
                skipped_convs.append(f"{conv_id}:current_protected")
            else:
                ok, info = call_delete_conversation(conv_id)
                if ok:
                    deleted_convs.append(conv_id)
                else:
                    skipped_convs.append(f"{conv_id}:failed({info})")

    if args.dry_run:
        print(f"[DRY-RUN] TOTAL_DIRS={len(targets)} TOTAL_FILES={total_files} TOTAL_BYTES={total_bytes}")
        return 0

    print(f"CLEANED_DIRS={';'.join(cleaned_dirs)}")
    print(f"FILES_REMOVED={total_files}")
    print(f"BYTES_FREED={total_bytes}")
    if pruned_parents:
        print(f"PRUNED_PARENTS={';'.join(pruned_parents)}")
    if deleted_convs:
        print(f"DELETED_CONVS={','.join(deleted_convs)}")
    if skipped_convs:
        print(f"SKIPPED_CONVS={','.join(skipped_convs)}")
    print("NEXT_STEP=delete_conversation_in_ui")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
