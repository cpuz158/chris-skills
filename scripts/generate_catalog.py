#!/usr/bin/env python3
"""Generate a Markdown catalog and an interactive HTML preview gallery for AI skills.

Zero third-party dependencies (Python 3.10+ stdlib only).
Scans `<skills-dir>/*/SKILL.md`, inspects `assets/overview.*` and `examples/*`,
and writes `catalog.md` and `index.html` into `--out-dir`.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
TEXT_EXTS = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".diff", ".html", ".csv"}
MAX_TEXT_PREVIEW_CHARS = 1600


@dataclass(frozen=True)
class ExampleItem:
    name: str
    kind: str  # "image" | "text" | "other"
    role: str  # "input" | "output" | "other"
    rel_path: str
    size_kb: float
    preview_text: str


@dataclass(frozen=True)
class SkillSpec:
    slug: str
    name: str
    description: str
    line_count: int
    approx_tokens: int
    has_readme: bool
    overview_image: str | None
    scripts: list[str]
    references: list[str]
    side_effects: list[str]
    examples: list[ExampleItem]


def parse_frontmatter(text: str) -> dict[str, str]:
    """Minimal YAML frontmatter parser for name and description (handles >, >-, |, |-)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}

    fm_lines: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        fm_lines.append(line)

    result: dict[str, str] = {}
    idx = 0
    while idx < len(fm_lines):
        raw = fm_lines[idx]
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw)
        if not match:
            idx += 1
            continue
        key, val = match.group(1), match.group(2).strip()
        if val in (">", ">-", "|", "|-"):
            block: list[str] = []
            idx += 1
            while idx < len(fm_lines) and (fm_lines[idx].startswith("  ") or fm_lines[idx].strip() == ""):
                block.append(fm_lines[idx].strip())
                idx += 1
            sep = " " if val.startswith(">") else "\n"
            result[key] = sep.join(part for part in block if part).strip()
        else:
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
            result[key] = val
            idx += 1
    return result


def detect_side_effects(skill_text: str, scripts: list[str]) -> list[str]:
    lower = skill_text.lower()
    flags: list[str] = []
    if scripts or any(tok in lower for tok in ("bash ", "run_command", "curl ", "shell", "```bash", "```sh")):
        flags.append("shell")
    if any(tok in lower for tok in ("image-generator", "invoke_subagent", "subagent")):
        flags.append("subagent")
    if any(tok in lower for tok in ("write_file", "edit_file", "overwrite", "mkdir", "init_session")):
        flags.append("file-write")
    if any(tok in lower for tok in ("http://", "https://", "mcp", "api", "webhook")):
        flags.append("network/api")
    if "ask_question" in lower:
        flags.append("interactive")
    return flags


def classify_role(filename: str) -> str:
    stem = Path(filename).stem.lower()
    if stem.startswith(("input", "before", "prompt", "fixture")):
        return "input"
    if stem.startswith(("output", "after", "result", "diff")):
        return "output"
    if "reference" in stem or "sample" in stem:
        return "reference"
    return "other"


def safe_relpath(target: Path, base_dir: Path) -> str:
    return Path(os.path.relpath(target.resolve(), base_dir.resolve())).as_posix()


def stage_media(src: Path, media_root: Path, slug: str, out_dir: Path) -> str:
    dest_dir = media_root / slug
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    shutil.copy2(src, dest)
    return safe_relpath(dest, out_dir)


def collect_examples(skill_dir: Path, slug: str, out_dir: Path, media_root: Path) -> list[ExampleItem]:
    ex_dir = skill_dir / "examples"
    if not ex_dir.is_dir():
        return []

    items: list[ExampleItem] = []
    for path in sorted(ex_dir.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        ext = path.suffix.lower()
        size_kb = round(path.stat().st_size / 1024, 1)
        if ext in IMAGE_EXTS:
            rel = stage_media(path, media_root, slug, out_dir)
            items.append(ExampleItem(path.name, "image", classify_role(path.name), rel, size_kb, ""))
        elif ext in TEXT_EXTS:
            rel = safe_relpath(path, out_dir)
            raw = path.read_text(encoding="utf-8", errors="replace")
            preview = raw[:MAX_TEXT_PREVIEW_CHARS]
            if len(raw) > MAX_TEXT_PREVIEW_CHARS:
                preview += "\n... (truncated)"
            items.append(ExampleItem(path.name, "text", classify_role(path.name), rel, size_kb, preview))
        else:
            rel = safe_relpath(path, out_dir)
            items.append(ExampleItem(path.name, "other", classify_role(path.name), rel, size_kb, ""))
    return items


def find_overview_image(skill_dir: Path, slug: str, out_dir: Path, media_root: Path) -> str | None:
    assets_dir = skill_dir / "assets"
    if not assets_dir.is_dir():
        return None
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = assets_dir / f"overview{ext}"
        if candidate.is_file():
            return stage_media(candidate, media_root, slug, out_dir)
    return None


def scan_skills(skills_dir: Path, out_dir: Path) -> list[SkillSpec]:
    media_root = out_dir / "media"
    if media_root.exists():
        shutil.rmtree(media_root)

    specs: list[SkillSpec] = []
    for entry in sorted(skills_dir.iterdir(), key=lambda p: p.name.lower()):
        skill_dir = entry.resolve()
        skill_md = skill_dir / "SKILL.md"
        if not skill_dir.is_dir() or not skill_md.is_file():
            continue

        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm = parse_frontmatter(text)
        name = fm.get("name") or entry.name
        description = fm.get("description") or "(no description)"

        scripts_dir = skill_dir / "scripts"
        scripts = sorted(p.name for p in scripts_dir.iterdir() if p.is_file()) if scripts_dir.is_dir() else []

        refs_dir = skill_dir / "references"
        references = sorted(p.name for p in refs_dir.iterdir() if p.is_file()) if refs_dir.is_dir() else []

        specs.append(
            SkillSpec(
                slug=entry.name,
                name=name,
                description=description,
                line_count=len(text.splitlines()),
                approx_tokens=max(1, len(text) // 4),
                has_readme=(skill_dir / "README.md").is_file(),
                overview_image=find_overview_image(skill_dir, entry.name, out_dir, media_root),
                scripts=scripts,
                references=references,
                side_effects=detect_side_effects(text, scripts),
                examples=collect_examples(skill_dir, entry.name, out_dir, media_root),
            )
        )
    return specs


def render_markdown(specs: list[SkillSpec]) -> str:
    lines = [
        "# Skills Preview Catalog",
        "",
        f"Total skills: **{len(specs)}**",
        "",
        "| Skill | Description | Size | Side Effects | Examples |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    for s in specs:
        desc = s.description.replace("|", "\\|")
        if len(desc) > 110:
            desc = desc[:107] + "..."
        effects = ", ".join(f"`{e}`" for e in s.side_effects) if s.side_effects else "-"
        ex_label = f"{len(s.examples)} files" if s.examples else "none"
        lines.append(
            f"| `{s.name}` | {desc} | {s.line_count}L (~{s.approx_tokens} tok) | {effects} | {ex_label} |"
        )

    lines.append("")
    for s in specs:
        lines.append(f"## `{s.name}`")
        lines.append("")
        lines.append(s.description)
        lines.append("")
        if s.overview_image:
            lines.append(f"![{s.name} overview]({s.overview_image})")
            lines.append("")
        if s.examples:
            lines.append("### Examples")
            lines.append("")
            for ex in s.examples:
                if ex.kind == "image":
                    lines.append(f"- **{ex.role}** (`{ex.name}`, {ex.size_kb} KB)")
                    lines.append("")
                    lines.append(f"  ![{ex.name}]({ex.rel_path})")
                    lines.append("")
                elif ex.kind == "text":
                    lines.append(f"- **{ex.role}** (`{ex.name}`, {ex.size_kb} KB)")
                    lines.append("")
                    lines.append("```text")
                    lines.append(ex.preview_text)
                    lines.append("```")
                    lines.append("")
    return "\n".join(lines)


def render_html(specs: list[SkillSpec], source_label: str) -> str:
    payload = json.dumps([asdict(s) for s in specs], ensure_ascii=False)
    safe_source = html.escape(source_label)
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI Skills Preview Gallery</title>
  <style>
    :root {{
      --bg: #f8f7f4;
      --card: #ffffff;
      --ink: #1f2328;
      --muted: #59636e;
      --border: #d8dee4;
      --accent: #0969da;
      --chip: #eef2f6;
      --warn-bg: #fff8c5;
      --warn-ink: #7d4e00;
      --ok-bg: #dafbe1;
      --ok-ink: #116329;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--ink);
      line-height: 1.5;
    }}
    header {{
      background: var(--card);
      border-bottom: 1px solid var(--border);
      padding: 20px 28px;
      position: sticky;
      top: 0;
      z-index: 10;
    }}
    .header-top {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
    }}
    h1 {{ margin: 0; font-size: 20px; }}
    .source {{ font-size: 12px; color: var(--muted); font-family: monospace; }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    input[type="search"] {{
      padding: 8px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      min-width: 240px;
      font-size: 14px;
    }}
    .chip {{
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--card);
      cursor: pointer;
      font-size: 13px;
    }}
    .chip.active {{
      background: var(--ink);
      color: #fff;
      border-color: var(--ink);
    }}
    main {{
      max-width: 1280px;
      margin: 24px auto;
      padding: 0 24px 60px;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
      gap: 18px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
    }}
    .card h2 {{
      margin: 0;
      font-size: 16px;
      font-family: monospace;
    }}
    .meta {{
      font-size: 12px;
      color: var(--muted);
      white-space: nowrap;
    }}
    .desc {{
      margin: 0;
      font-size: 13.5px;
      color: #32383f;
    }}
    .badges {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .badge {{
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 6px;
      background: var(--chip);
      color: var(--ink);
    }}
    .badge.effect {{ background: var(--warn-bg); color: var(--warn-ink); }}
    .badge.ok {{ background: var(--ok-bg); color: var(--ok-ink); }}
    .tabs {{
      display: flex;
      gap: 6px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 6px;
    }}
    .tab {{
      border: none;
      background: transparent;
      font-size: 12.5px;
      padding: 4px 8px;
      border-radius: 6px;
      cursor: pointer;
      color: var(--muted);
    }}
    .tab.active {{
      background: var(--chip);
      color: var(--ink);
      font-weight: 600;
    }}
    .preview-box {{
      background: #fafbfc;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px;
      font-size: 12.5px;
    }}
    .preview-box img {{
      width: 100%;
      height: auto;
      border-radius: 6px;
      display: block;
      margin-top: 6px;
      border: 1px solid var(--border);
    }}
    .preview-box pre {{
      margin: 6px 0 0;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 12px;
      max-height: 220px;
      overflow: auto;
      background: #fff;
      padding: 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
    }}
    .empty {{
      color: var(--muted);
      font-style: italic;
    }}
    .ex-item {{ margin-bottom: 10px; }}
    .ex-item:last-child {{ margin-bottom: 0; }}
    .role-tag {{
      display: inline-block;
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      padding: 1px 6px;
      border-radius: 4px;
      background: var(--chip);
      margin-right: 6px;
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-top">
      <h1>AI Skills Preview Gallery (<span id="count">0</span>)</h1>
      <span class="source">{safe_source}</span>
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="스킬 이름, 설명, 부작용 검색..." />
      <button class="chip active" data-filter="all">전체</button>
      <button class="chip" data-filter="examples">실제 예시 있음</button>
      <button class="chip" data-filter="overview">개요 이미지 있음</button>
      <button class="chip" data-filter="shell">shell 사용</button>
    </div>
  </header>
  <main>
    <div id="grid" class="grid"></div>
  </main>

  <script>
    const SKILLS = {payload};
    let currentFilter = "all";
    const tabState = {{}};

    function esc(str) {{
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function defaultTab(s) {{
      if (s.examples.length > 0) return "examples";
      if (s.overview_image) return "overview";
      return "spec";
    }}

    function renderTabBody(s, tab) {{
      if (tab === "examples") {{
        if (!s.examples.length) {{
          return `<div class="empty">examples/ 폴더에 실제 입출력 예시가 아직 없습니다.</div>`;
        }}
        return s.examples.map(ex => {{
          const head = `<span class="role-tag">${{esc(ex.role)}}</span><code>${{esc(ex.name)}}</code> (${{ex.size_kb}} KB)`;
          if (ex.kind === "image") {{
            return `<div class="ex-item">${{head}}<img src="${{esc(ex.rel_path)}}" alt="${{esc(ex.name)}}" loading="lazy" /></div>`;
          }}
          if (ex.kind === "text") {{
            return `<div class="ex-item">${{head}}<pre>${{esc(ex.preview_text)}}</pre></div>`;
          }}
          return `<div class="ex-item">${{head}}</div>`;
        }}).join("");
      }}
      if (tab === "overview") {{
        if (!s.overview_image) {{
          return `<div class="empty">assets/overview.* 이미지가 없습니다.</div>`;
        }}
        return `<img src="${{esc(s.overview_image)}}" alt="${{esc(s.name)}} overview" loading="lazy" />`;
      }}
      const scripts = s.scripts.length ? s.scripts.map(esc).join(", ") : "없음";
      const refs = s.references.length ? s.references.map(esc).join(", ") : "없음";
      return `
        <div><strong>줄 수:</strong> ${{s.line_count}}줄 (약 ${{s.approx_tokens}} 토큰)</div>
        <div><strong>scripts/:</strong> ${{scripts}}</div>
        <div><strong>references/:</strong> ${{refs}}</div>
        <div><strong>README.md:</strong> ${{s.has_readme ? "있음" : "없음"}}</div>
      `;
    }}

    function render() {{
      const query = document.getElementById("q").value.trim().toLowerCase();
      const filtered = SKILLS.filter(s => {{
        if (currentFilter === "examples" && !s.examples.length) return false;
        if (currentFilter === "overview" && !s.overview_image) return false;
        if (currentFilter === "shell" && !s.side_effects.includes("shell")) return false;
        if (!query) return true;
        const hay = [s.name, s.description, ...s.side_effects].join(" ").toLowerCase();
        return hay.includes(query);
      }});

      document.getElementById("count").textContent = filtered.length;
      const grid = document.getElementById("grid");
      grid.innerHTML = filtered.map(s => {{
        const activeTab = tabState[s.slug] || defaultTab(s);
        const badges = [
          s.examples.length ? `<span class="badge ok">examples ${{s.examples.length}}</span>` : "",
          ...s.side_effects.map(e => `<span class="badge effect">${{esc(e)}}</span>`),
          s.scripts.length ? `<span class="badge">scripts ${{s.scripts.length}}</span>` : "",
          s.references.length ? `<span class="badge">refs ${{s.references.length}}</span>` : "",
        ].filter(Boolean).join("");

        return `
          <article class="card">
            <div class="card-head">
              <h2>${{esc(s.name)}}</h2>
              <span class="meta">${{s.line_count}}L · ~${{s.approx_tokens}} tok</span>
            </div>
            <p class="desc">${{esc(s.description)}}</p>
            <div class="badges">${{badges}}</div>
            <div class="tabs">
              <button class="tab ${{activeTab === 'examples' ? 'active' : ''}}" data-slug="${{esc(s.slug)}}" data-tab="examples">Examples (${{s.examples.length}})</button>
              <button class="tab ${{activeTab === 'overview' ? 'active' : ''}}" data-slug="${{esc(s.slug)}}" data-tab="overview">Overview</button>
              <button class="tab ${{activeTab === 'spec' ? 'active' : ''}}" data-slug="${{esc(s.slug)}}" data-tab="spec">Spec</button>
            </div>
            <div class="preview-box">${{renderTabBody(s, activeTab)}}</div>
          </article>
        `;
      }}).join("");

      grid.querySelectorAll(".tab").forEach(btn => {{
        btn.addEventListener("click", () => {{
          tabState[btn.dataset.slug] = btn.dataset.tab;
          render();
        }});
      }});
    }}

    document.getElementById("q").addEventListener("input", render);
    document.querySelectorAll(".chip").forEach(chip => {{
      chip.addEventListener("click", () => {{
        document.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
        chip.classList.add("active");
        currentFilter = chip.dataset.filter;
        render();
      }});
    }});

    render();
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AI skill preview catalog (Markdown + HTML).")
    parser.add_argument("--skills-dir", required=True, help="Directory containing skill folders.")
    parser.add_argument("--out-dir", required=True, help="Output directory for catalog.md and index.html.")
    args = parser.parse_args()

    skills_dir = Path(args.skills_dir).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    specs = scan_skills(skills_dir, out_dir)
    md_path = out_dir / "catalog.md"
    html_path = out_dir / "index.html"

    md_path.write_text(render_markdown(specs), encoding="utf-8")
    source_label = Path(args.skills_dir).as_posix()
    html_path.write_text(render_html(specs, source_label), encoding="utf-8")

    print(f"Scanned {len(specs)} skills from {skills_dir}")
    print(f"Wrote {md_path}")
    print(f"Wrote {html_path}")


if __name__ == "__main__":
    main()
