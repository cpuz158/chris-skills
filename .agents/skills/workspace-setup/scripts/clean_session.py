#!/usr/bin/env python3
"""Clean (permanently delete) workspace-setup session folder(s) and all their data.

Supports:
- --current : clean the active conversation's session folder
- <paths>   : clean specific session folder(s)
- --all     : clean ALL workspace-setup session folders under --root
              (requires --confirm-all unless --dry-run is set)
- --orphans : clean session folders whose conversation ID no longer exists in
              Antigravity (left behind after deleting conversations in the UI)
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
from typing import List, Optional, Set, Tuple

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


SESSIONS_DIRNAME = ".sessions"


def session_bases(root: Path) -> List[Path]:
    """Directories that hold session folders: the workspace root and, if present, root/.sessions."""
    bases = [root]
    sessions = root / SESSIONS_DIRNAME
    if sessions.is_dir():
        bases.append(sessions)
    return bases


def is_workspace_context(ctx_path: Path) -> bool:
    if not ctx_path.is_file():
        return False
    return "**대화 ID**" in ctx_path.read_text(encoding="utf-8", errors="replace")


def find_all_session_dirs(root: Path) -> List[Path]:
    matches: List[Path] = []
    for base in session_bases(root):
        for depth_glob in ("*/context.md", "*/*/context.md"):
            for ctx in sorted(base.glob(depth_glob)):
                if not is_workspace_context(ctx):
                    continue
                parent = ctx.parent.resolve()
                if parent not in matches:
                    matches.append(parent)
    return matches


def find_by_conv_id(root: Path, conv_id: str) -> List[Path]:
    return [d for d in find_all_session_dirs(root) if extract_conv_id(d / "context.md") == conv_id]


def call_conversation_api(method: str, payload: dict) -> Tuple[bool, str, Optional[dict]]:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "")
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    if not addr or not csrf:
        return False, "missing_env", None
    url = f"http://{addr}/product.v1.ConversationService/{method}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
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
            body = json.loads(resp.read().decode("utf-8")) if ok else None
            return ok, f"http={resp.status},content_type={ct or 'none'}", body
    except urllib.error.HTTPError as e:
        return False, f"http={e.code}", None
    except Exception as e:
        return False, str(e), None


def list_live_conversation_ids(project_id: str = "") -> Optional[Set[str]]:
    ids: Set[str] = set()
    page_token = ""
    while True:
        payload: dict = {"pageSize": 100, "includeArchived": True}
        if project_id:
            payload["projectId"] = project_id
        if page_token:
            payload["pageToken"] = page_token
        ok, _, data = call_conversation_api("ListConversations", payload)
        if not ok or data is None:
            return None
        for c in data.get("conversations", []):
            cid = c.get("id")
            if cid:
                ids.add(cid)
        page_token = data.get("nextPageToken", "")
        if not page_token:
            break
    return ids


def is_safe_session_dir(target: Path, root: Path, force: bool) -> Tuple[bool, str]:
    resolved = target.resolve()
    root_resolved = root.resolve()
    home_resolved = Path.home().resolve()
    if resolved in (Path("/"), home_resolved, root_resolved):
        return False, f"refusing to delete protected directory: {resolved}"
    if not resolved.is_dir():
        return False, f"directory not found: {resolved}"
    if not force and not is_workspace_context(resolved / "context.md"):
        return False, f"not a workspace-setup session dir (missing context.md with '**대화 ID**'; use --force to override): {resolved}"
    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Delete workspace-setup session folder(s) and all files inside them."
    )
    parser.add_argument(
        "sessions",
        nargs="*",
        help="Session directory path(s) to delete. Omit and pass --current, --all, or --orphans.",
    )
    parser.add_argument(
        "--current",
        action="store_true",
        help="Automatically locate and clean the session folder for $ANTIGRAVITY_CONVERSATION_ID.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Clean ALL workspace-setup session folders under --root (requires --confirm-all unless --dry-run).",
    )
    parser.add_argument(
        "--orphans",
        action="store_true",
        help="Clean only session folders whose conversation ID no longer exists in Antigravity.",
    )
    parser.add_argument(
        "--confirm-all",
        action="store_true",
        help="Required confirmation flag when executing --all without --dry-run.",
    )
    parser.add_argument(
        "--root",
        default=".",
        help="Workspace root directory (used with --current/--all/--orphans and empty-parent pruning; default: cwd).",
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

    mode_count = sum(bool(x) for x in (args.current, args.all, args.orphans, bool(args.sessions)))
    if mode_count > 1:
        print("Error: specify only one of --current, --all, --orphans, or explicit session paths.", file=sys.stderr)
        return 1

    root = Path(args.root).expanduser().resolve()
    current_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
    current_project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "")

    targets: List[Path] = []
    if args.all:
        if not args.dry_run and not args.confirm_all:
            print(
                "Error: --all deletes every session folder in the workspace. "
                "Preview with --dry-run first and pass --confirm-all after explicit user confirmation.",
                file=sys.stderr,
            )
            return 2
        targets = find_all_session_dirs(root)
        if not targets and not args.delete_conversations:
            print(f"No workspace-setup session folders found under {root}.")
            return 0
    elif args.orphans:
        live_ids = list_live_conversation_ids()
        if live_ids is None:
            print("Error: failed to query live conversations from ConversationService.", file=sys.stderr)
            return 1
        for d in find_all_session_dirs(root):
            cid = extract_conv_id(d / "context.md")
            if not cid or cid not in live_ids:
                targets.append(d)
        if not targets:
            print(f"No orphan session folders found under {root}.")
            return 0
    elif args.current or not args.sessions:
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
    convs_to_delete: List[str] = []
    deleted_convs: List[str] = []
    skipped_convs: List[str] = []

    for t in targets:
        files, nbytes = dir_stats(t)
        conv_id = extract_conv_id(t / "context.md")
        total_files += files
        total_bytes += nbytes
        if args.delete_conversations and conv_id and conv_id not in convs_to_delete:
            convs_to_delete.append(conv_id)

        if args.dry_run:
            print(f"[DRY-RUN] CLEAN_DIR={t} (files={files}, bytes={nbytes}, conv_id={conv_id or 'unknown'})")
            continue

        parent = t.parent
        shutil.rmtree(t)
        cleaned_dirs.append(str(t))

        # Prune empty month/category parent folder if it sits directly under root
        if not args.no_prune_parent and parent not in session_bases(root) and parent.parent in session_bases(root):
            try:
                if parent.is_dir() and not any(parent.iterdir()):
                    parent.rmdir()
                    pruned_parents.append(str(parent))
            except OSError:
                pass

    # When --all --delete-conversations is set, also include all other conversations
    # in the current project ($ANTIGRAVITY_PROJECT_ID) so conversations without a
    # recorded ID in context.md are not left behind.
    if args.all and args.delete_conversations and current_project_id:
        proj_ids = list_live_conversation_ids(project_id=current_project_id)
        if proj_ids is not None:
            for cid in sorted(proj_ids):
                if cid not in convs_to_delete:
                    convs_to_delete.append(cid)

    if args.dry_run:
        print(f"[DRY-RUN] TOTAL_DIRS={len(targets)} TOTAL_FILES={total_files} TOTAL_BYTES={total_bytes}")
        if args.delete_conversations:
            deletable = [cid for cid in convs_to_delete if not (current_conv_id and cid == current_conv_id)]
            print(f"[DRY-RUN] CONVS_TO_DELETE={len(deletable)} (current_protected={bool(current_conv_id)})")
        return 0

    if args.delete_conversations:
        for cid in convs_to_delete:
            if current_conv_id and cid == current_conv_id:
                skipped_convs.append(f"{cid}:current_protected")
            else:
                ok, info, _ = call_conversation_api("DeleteConversation", {"conversationId": cid})
                if ok:
                    deleted_convs.append(cid)
                else:
                    skipped_convs.append(f"{cid}:failed({info})")

    print(f"CLEANED_COUNT={len(cleaned_dirs)}")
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
