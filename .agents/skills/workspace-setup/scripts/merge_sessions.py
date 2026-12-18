#!/usr/bin/env python3
"""Merge multiple workspace-setup session folders into the latest-dated session.

Copies non-context artifacts, merges context.md content (tags, TL;DR, goals,
decisions, progress logs, files, next steps, merged session provenance),
deletes merged source folders, and deletes merged source conversations via
Antigravity ConversationService/DeleteConversation by default (unless
--keep-conversations is specified).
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
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

FOLDER_RE = re.compile(
    r"^(\d{4}-\d{2}-\d{2}|\d{2}-\d{2}-\d{2}|\d{8}|\d{6}|\d{2}-\d{2}|\d{4}\.\d{2}\.\d{2}|\d{2}\.\d{2}\.\d{2}),\s*(.+)$"
)
CONV_ID_RE = re.compile(r"^\s*-\s*\*\*대화 ID\*\*:\s*`([^`]+)`", re.MULTILINE)
TAGS_RE = re.compile(r"^\s*-\s*\*\*태그\*\*:\s*(.+)$", re.MULTILINE)
CREATED_RE = re.compile(r"^\s*-\s*\*\*생성 일시\*\*:\s*(.+)$", re.MULTILINE)
CATEGORY_RE = re.compile(r"^\s*-\s*\*\*대주제\*\*:\s*(.+)$", re.MULTILINE)


def normalize_date(date_str: str, fallback_year: str = "") -> str:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_str):
        return date_str
    if re.fullmatch(r"\d{2}-\d{2}-\d{2}", date_str):
        return f"20{date_str}"
    if re.fullmatch(r"\d{8}", date_str):
        return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
    if re.fullmatch(r"\d{6}", date_str):
        return f"20{date_str[:2]}-{date_str[2:4]}-{date_str[4:6]}"
    if re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", date_str):
        return date_str.replace(".", "-")
    if re.fullmatch(r"\d{2}\.\d{2}\.\d{2}", date_str):
        return f"20{date_str.replace('.', '-')}"
    if re.fullmatch(r"\d{2}-\d{2}", date_str):
        yr = fallback_year or str(datetime.now().year)
        return f"{yr}-{date_str}"
    return date_str


def parse_folder_meta(path: Path) -> Tuple[str, str, str]:
    """Return (raw_date, normalized_YYYY_MM_DD, topic)."""
    m = FOLDER_RE.match(path.name)
    if not m:
        raise ValueError(
            f"Session folder name must start with a supported date preset followed by ', <topic>': {path}"
        )
    raw_date = m.group(1)
    fallback_year = ""
    if re.fullmatch(r"\d{2}-\d{2}", raw_date):
        parent_m = re.match(r"^(\d{4})-\d{2}$", path.parent.name)
        if parent_m:
            fallback_year = parent_m.group(1)
        else:
            ctx = path / "context.md"
            if ctx.exists():
                cm = CREATED_RE.search(ctx.read_text(encoding="utf-8"))
                if cm and re.match(r"^\d{4}", cm.group(1).strip()):
                    fallback_year = cm.group(1).strip()[:4]
    return raw_date, normalize_date(raw_date, fallback_year), m.group(2).strip()


def extract_category(text: str) -> str:
    m = CATEGORY_RE.search(text)
    return m.group(1).strip() if m else ""


def extract_conv_id(text: str) -> str:
    m = CONV_ID_RE.search(text)
    if not m:
        return ""
    val = m.group(1).strip()
    return "" if val in ("", "unknown") else val


def extract_tags(text: str) -> List[str]:
    m = TAGS_RE.search(text)
    if not m:
        return []
    line = m.group(1).strip()
    if line.startswith("("):
        return []
    return [t.lower() for t in re.findall(r"#[A-Za-z0-9가-힣_-]+", line)]


def extract_created(text: str) -> str:
    m = CREATED_RE.search(text)
    return m.group(1).strip() if m else ""


def parse_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, str] = {}
    current: Optional[str] = None
    buf: List[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(buf).strip()
            current = line[3:].strip()
            buf = []
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).strip()
    return sections


def sanitize_topic(topic: str) -> str:
    s = topic.strip()
    s = re.sub(r'[\\/:*?"<>|]+', "-", s)
    s = re.sub(r"\s+", " ", s).strip(" .-")
    return s or "untitled"


def call_conversation_api(method: str, payload: dict) -> Tuple[bool, str]:
    addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "")
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "")
    if not addr or not csrf:
        return False, "missing_env"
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
            return ok, f"http={resp.status},content_type={ct or 'none'}"
    except urllib.error.HTTPError as e:
        return False, f"http={e.code}"
    except Exception as e:
        return False, str(e)


def merge_tags(tag_lists: List[List[str]]) -> str:
    seen: List[str] = []
    for lst in tag_lists:
        for t in lst:
            if t not in seen:
                seen.append(t)
    return " ".join(seen) if seen else "(예: #주제 #키워드)"


def merge_section_bodies(
    section_name: str,
    target_body: str,
    source_entries: List[Tuple[str, str]],
) -> str:
    blocks: List[str] = []
    tb = target_body.strip()
    if tb and not tb.startswith("- ("):
        blocks.append(tb)
    for src_name, body in source_entries:
        b = body.strip()
        if not b or b.startswith("- ("):
            continue
        blocks.append(f"### 병합 출처: {src_name}\n\n{b}")
    if not blocks:
        return target_body.strip() or "- (내용 없음)"
    return "\n\n".join(blocks)


def copy_artifacts(src_dir: Path, dst_dir: Path, dry_run: bool) -> List[str]:
    moved: List[str] = []
    for item in sorted(src_dir.iterdir()):
        if item.name == "context.md":
            continue
        dst_path = dst_dir / item.name
        if dst_path.exists():
            alt_root = dst_dir / "merged-assets" / src_dir.name
            dst_path = alt_root / item.name
        if not dry_run:
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            if item.is_dir():
                shutil.copytree(item, dst_path, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dst_path)
        moved.append(str(dst_path))
    return moved


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Merge multiple workspace-setup sessions into the latest-dated session."
    )
    parser.add_argument(
        "sessions",
        nargs="+",
        help="Paths to session directories (at least 2). The latest-dated directory is chosen as target unless --target is specified.",
    )
    parser.add_argument(
        "--target",
        help="Explicit target session directory (must be one of the sessions or an existing session dir).",
    )
    parser.add_argument(
        "--topic",
        help="Optional new topic name for the merged target session (renames folder and updates title).",
    )
    conv_group = parser.add_mutually_exclusive_group()
    conv_group.add_argument(
        "--delete-conversations",
        action="store_true",
        help="Delete merged source conversations via Antigravity ConversationService/DeleteConversation (default).",
    )
    conv_group.add_argument(
        "--keep-conversations",
        action="store_true",
        help="Keep merged source conversations in Antigravity instead of deleting them.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview merge plan without modifying files or calling APIs.",
    )
    args = parser.parse_args()

    dirs: List[Path] = []
    seen_resolved = set()
    for raw in args.sessions:
        p = Path(raw).expanduser().resolve()
        if not p.is_dir():
            print(f"Error: session directory not found: {raw}", file=sys.stderr)
            return 1
        if p not in seen_resolved:
            seen_resolved.add(p)
            dirs.append(p)

    if args.target:
        target_dir = Path(args.target).expanduser().resolve()
        if not target_dir.is_dir():
            print(f"Error: target directory not found: {args.target}", file=sys.stderr)
            return 1
        if target_dir not in seen_resolved:
            dirs.append(target_dir)
    else:
        # Sort by (normalized YYYY-MM-DD, mtime, name) and pick the latest
        def sort_key(p: Path) -> Tuple[str, float, str]:
            _, norm_date, _ = parse_folder_meta(p)
            ctx = p / "context.md"
            mtime = ctx.stat().st_mtime if ctx.exists() else p.stat().st_mtime
            return (norm_date, mtime, p.name)

        target_dir = sorted(dirs, key=sort_key)[-1]

    source_dirs = [d for d in dirs if d != target_dir]
    if not source_dirs:
        print("Error: at least 2 distinct session directories are required to merge.", file=sys.stderr)
        return 1

    # Sort sources chronologically
    source_dirs.sort(key=lambda p: (parse_folder_meta(p)[1], p.name))

    target_raw_date, target_norm_date, target_topic = parse_folder_meta(target_dir)
    target_ctx_path = target_dir / "context.md"
    target_text = target_ctx_path.read_text(encoding="utf-8") if target_ctx_path.exists() else ""
    target_conv_id = extract_conv_id(target_text)
    target_category = extract_category(target_text)
    target_created = extract_created(target_text) or datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")
    target_sections = parse_sections(target_text)

    source_infos = []
    for sd in source_dirs:
        _, sdate, stopic = parse_folder_meta(sd)
        sctx_path = sd / "context.md"
        stext = sctx_path.read_text(encoding="utf-8") if sctx_path.exists() else ""
        source_infos.append(
            {
                "dir": sd,
                "name": sd.name,
                "date": sdate,
                "topic": stopic,
                "conv_id": extract_conv_id(stext),
                "tags": extract_tags(stext),
                "sections": parse_sections(stext),
            }
        )

    final_topic = sanitize_topic(args.topic) if args.topic else target_topic
    final_session_name = f"{target_raw_date}, {final_topic}"
    final_title_name = (
        f"{target_norm_date[2:]}, {final_topic}"
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", target_raw_date)
        else f"{target_raw_date}, {final_topic}"
    )
    final_dir = target_dir.parent / final_session_name

    delete_convs = not args.keep_conversations

    if args.dry_run:
        print(f"[DRY-RUN] TARGET_DIR={final_dir}")
        print(f"[DRY-RUN] TARGET_CONV_ID={target_conv_id or 'unknown'}")
        print(f"[DRY-RUN] TITLE_NAME={final_title_name}")
        for si in source_infos:
            print(f"[DRY-RUN] SOURCE_DIR={si['dir']} (conv_id={si['conv_id'] or 'unknown'})")
        print(f"[DRY-RUN] DELETE_CONVERSATIONS={delete_convs}")
        return 0

    # Rename target dir if --topic changed it
    if final_dir != target_dir:
        if final_dir.exists():
            print(f"Error: renamed target directory already exists: {final_dir}", file=sys.stderr)
            return 1
        target_dir.rename(final_dir)
        target_dir = final_dir
        target_ctx_path = target_dir / "context.md"

    # Copy non-context artifacts
    copied_files: List[str] = []
    for si in source_infos:
        copied_files.extend(copy_artifacts(si["dir"], target_dir, dry_run=False))

    # Build merged context.md
    all_tags = [extract_tags(target_text)] + [si["tags"] for si in source_infos]
    merged_tags_str = merge_tags(all_tags)
    now_iso = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %z")

    section_order = [
        "핵심 요약 (TL;DR)",
        "목표 (Goal)",
        "결정 사항 (Decisions)",
        "진행 로그 (Progress Log)",
        "관련 파일 (Files & Artifacts)",
        "다음 단계 (Next Steps)",
    ]

    merged_sections: Dict[str, str] = {}
    for sec in section_order:
        src_entries = [(si["name"], si["sections"].get(sec, "")) for si in source_infos]
        merged_sections[sec] = merge_section_bodies(
            sec,
            target_sections.get(sec, ""),
            src_entries,
        )

    # Append merge log entry
    merged_names_str = ", ".join(f"`{si['name']}`" for si in source_infos)
    merged_sections["진행 로그 (Progress Log)"] += (
        f"\n- [{now_iso}] 유사 세션 병합 완료: {merged_names_str}"
    )

    if copied_files:
        extra_files = "\n".join(f"- `{p}`" for p in copied_files)
        merged_sections["관련 파일 (Files & Artifacts)"] += f"\n{extra_files}"

    # Preserve any previously recorded merged sessions
    prev_merged = target_sections.get("병합된 세션 (Merged Sessions)", "").strip()
    new_merged_lines = [
        f"- `{si['name']}` (대화 ID: `{si['conv_id'] or 'unknown'}`, 병합 일시: {now_iso})"
        for si in source_infos
    ]
    merged_history = "\n".join([p for p in [prev_merged, *new_merged_lines] if p])

    lines = [
        f"# {final_session_name}",
        "",
        f"- **생성 일시**: {target_created}",
    ]
    if target_category:
        lines.append(f"- **대주제**: {target_category}")
    lines.extend([
        f"- **주제**: {final_topic}",
        f"- **태그**: {merged_tags_str}",
        f"- **대화 ID**: `{target_conv_id or 'unknown'}`",
        "",
    ])
    for sec in section_order:
        lines.extend([f"## {sec}", "", merged_sections[sec], ""])
    lines.extend(["## 병합된 세션 (Merged Sessions)", "", merged_history, ""])

    target_ctx_path.write_text("\n".join(lines), encoding="utf-8")

    # Update target conversation title if topic changed
    title_updated = "unchanged"
    if args.topic and target_conv_id:
        ok, info = call_conversation_api(
            "UpdateConversation",
            {"conversationId": target_conv_id, "annotations": {"title": final_title_name}},
        )
        title_updated = "ok" if ok else f"failed({info})"

    # Delete source folders and prune empty month/category parents
    deleted_dirs: List[str] = []
    pruned_parents: List[str] = []
    for si in source_infos:
        src_dir = si["dir"]
        parent = src_dir.parent
        shutil.rmtree(src_dir)
        deleted_dirs.append(str(src_dir))
        if parent != target_dir.parent and parent.is_dir():
            try:
                if not any(parent.iterdir()):
                    parent.rmdir()
                    pruned_parents.append(str(parent))
            except OSError:
                pass

    # Delete source conversations by default unless --keep-conversations is set
    current_conv_id = os.environ.get("ANTIGRAVITY_CONVERSATION_ID", "")
    deleted_convs: List[str] = []
    skipped_convs: List[str] = []
    if delete_convs:
        for si in source_infos:
            cid = si["conv_id"]
            if not cid:
                skipped_convs.append(f"{si['name']}:no_id")
                continue
            if cid == target_conv_id or (current_conv_id and cid == current_conv_id):
                skipped_convs.append(f"{cid}:protected")
                continue
            ok, info = call_conversation_api("DeleteConversation", {"conversationId": cid})
            if ok:
                deleted_convs.append(cid)
            else:
                skipped_convs.append(f"{cid}:failed({info})")

    print(f"TARGET_DIR={target_dir}")
    print(f"TARGET_CONV_ID={target_conv_id or 'unknown'}")
    print(f"TITLE_NAME={final_title_name}")
    print(f"TITLE_UPDATED={title_updated}")
    print(f"MERGED_COUNT={len(source_infos)}")
    print(f"DELETED_DIRS={';'.join(deleted_dirs)}")
    if pruned_parents:
        print(f"PRUNED_PARENTS={';'.join(pruned_parents)}")
    print(f"DELETED_CONVS={','.join(deleted_convs)}")
    if skipped_convs:
        print(f"SKIPPED_CONVS={','.join(skipped_convs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
