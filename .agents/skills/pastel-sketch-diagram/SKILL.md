---
name: pastel-sketch-diagram
description: >-
  Converts technical documents, notes, market analyses, architectures, workflows,
  or concepts into publication-ready 16:9 hand-drawn colored-pencil and soft-pastel
  sketchnote infographics. Analyzes content structure, selects from 18 visual layout
  archetypes, asks the user to choose a background mode (Light paper, Dark paper,
  Pure White, or Pure Black) and label language (Korean, English, or Mixed Korean &
  English) when unspecified, composes an open-ended color theme across any hue,
  harmony, or pigment richness, and generates clean diagrams with crisp icons and
  legible typography. Use whenever the user asks to draw, visualize, or illustrate
  a context as a pastel pencil sketch diagram or sketchnote infographic.
---

# Pastel Sketch Diagram

Convert any source context into a **2D hand-drawn colored-pencil & chalk-pastel sketchnote infographic** by separating **Layout Structure** ([references/layouts.md](./references/layouts.md)) from **Open Color & Dry-Media Style** ([references/style-guide.md](./references/style-guide.md)).

## Invariants

1. **Faithful Data**: Preserve exact numbers, dates, tickers, and names verbatim. Strip any secrets or credentials.
2. **Structure First**: Classify the information pattern before drawing; never dump raw prose into the generator.
3. **Focal Hierarchy & Breathing Room**: Every diagram needs 1 dominant visual focal point, 3–5 groups max (2–3 short items each), and 20–25% open textured paper whitespace.
4. **Dry-Media Craft**: Use 2–5 harmonized colors with high text contrast and matte colored-pencil/chalk texture (no glossy digital gradients, neon glow, or 3D shading).
5. **No Bitmap Text Patching**: Generate via `image-generator`. If text has typos or garbled strokes, fix the prompt and regenerate.

## Workflow

### Step 1: Analyze Content & Pattern
Extract a compact blueprint from the user's context:
1. **Headline**: 1 concise title + optional 1-line subtitle.
2. **Fact Anchors**: Exact numbers, dates, and terms that must appear verbatim.
3. **Layout Archetype**: Pick 1 of the 18 archetypes from [references/layouts.md](./references/layouts.md) matching the content structure.
4. **Aspect & Stated Preferences**: Default **16:9 landscape** (`9:16` or `1:1` if requested). Note whether the user already specified **background mode** (Light/Dark/White/Black) or **label language** (`ko`, `en`, or `ko+en`).

### Step 2: Confirm Missing Choices, Then Compose Color Theme
Read [references/layouts.md](./references/layouts.md) and [references/style-guide.md](./references/style-guide.md).

#### Mandatory Pre-Generation Gate (Single `ask_question` Call)
Never guess randomly between background modes or assume label language when unspecified. Ask **all missing items in one `ask_question` call** (in the user's language):
1. **Background Mode** (if unspecified):
   - `(Recommended)` Light background (Cream, Ivory, Tinted Pastel, or Warm Kraft paper + dark ink)
   - Dark background (Slate Chalkboard, Deep Blueprint Navy, Charcoal, or Dark Forest + luminous chalk ink)
   - White / 화이트 background (Pure White `#FFFFFF` clean studio ground + crisp dark ink — seamless for white docs/slides)
   - Black / 블랙 background (Pure Black `#000000` / Obsidian Matte ground + bright luminous chalk ink — high-contrast dark mode/keynotes)
2. **Label Language** (if unspecified):
   - **한글 (Korean)**, **영어 (English)**, or **한글 + 영어 혼용 (Mixed Korean & English)** — mark `(Recommended)` on the single best fit for the source content.

Skip any item already specified (e.g., `"화이트"`, `"블랙"`, `"흰 배경"`, `"검은 배경"`, `"다크 칠판"`, `"크래프트"`, `"영어로"`, `"한영 혼용"`, hex ground) or explicitly delegated (`"알아서 골라줘"`). If the user explicitly asks to explore directions, include 2–3 distinct `Layout × Color Theme` options in the same prompt.

#### Theme Composition
Honor user-specified colors/mood/hex codes first. Otherwise compose a fresh theme inside the chosen Light/Dark/White/Black mode using Axes A–C and the 14 mode-tagged seeds in [references/style-guide.md](./references/style-guide.md).

### Step 3: Build Visual Spec
- **Focal Anchor**: Define 1 clear centerpiece matching the layout.
- **Label Economy** (per [references/style-guide.md](./references/style-guide.md) §3): Korean **2–10 chars**, English **2–5 words**, Mixed **2–10 Korean chars + exact English terms**, max 2 short lines per node.
- **Icons**: Pair 1 simple 3–6 stroke hand-drawn icon per key item.

### Step 4: Generate Image
Invoke `image-generator` with English art-direction instructions and double-quoted exact rendered text labels:

```text
Create a clean, publication-ready <ASPECT_RATIO, default 16:9 widescreen> hand-drawn sketchnote infographic on <PAPER_TONE_AND_SURFACE, e.g. "warm cream textured drawing paper (#FAF6EE)" | "clean pure white (#FFFFFF) background" | "solid matte pure black (#000000) background">.

Art Style & Texture:
- <PIGMENT_AND_TEXTURE_PRESET from style-guide.md Axis C> editorial sketchnote style: visible fine drawing-paper tooth/grain, authentic hand-shaded pigment washes, and organic colored-pencil or chalk stroke character.
- Crisp, slightly organic hand-drawn <INK_TONE> outlines (<INK_HEX>) with consistent medium stroke weight.
- Custom <THEME_NAME> color palette (<HARMONY_TYPE> harmony): <2_TO_5_NAMED_COLORS_WITH_HEX_AND_ROLES>, paired with <INNER_SURFACE_HEX> card/label surfaces, generous open paper breathing room (20-25%), and clear visual hierarchy.
- Charming 3-6 stroke hand-drawn line icons lightly shaded with matching colored-pencil or chalk accents.
- Clean, highly legible neat <TEXT_LANGUAGE_SPEC from style-guide.md §3> in high-contrast <TEXT_INK_TONE> (<TEXT_INK_HEX>). Ensure every single character is crisp, well-formed, and 100% accurately spelled.
- Strictly 2D hand-drawn illustration filling the full frame edge-to-edge. No 3D renders, no photorealism, no glossy digital gradients, no drop shadows, no device frames, no cluttered background doodles.

Layout & Visual Hierarchy:
- Layout Archetype: <CHOSEN_LAYOUT from layouts.md — spatial geometry, size contrast, focal anchor>
- Top Center Title: "<TITLE>"
- Optional Subtitle (smaller muted <INK_TONE>): "<SUBTITLE>"
- Focal Visual Centerpiece: <Dominant visual metaphor/hero element>
- Visual Sections & Nodes:
  - <Section 1 Name & Position> (<color_1_name> <color_1_hex> highlight/header):
    - Header / Badge: "<SECTION_1_HEADER>"
    - Item 1: [<icon> icon] "<LABEL_1>" (optional bold metric: "<METRIC>")
    - Item 2: [<icon> icon] "<LABEL_2>"
  - <Section 2 ...>
- Connectors & Flow: <Explicitly state every hand-drawn arrow, curve, bridge, waterline, or dotted connector>
- Sketchnote Accents: Subtle pastel/chalk highlighter swipes behind key metrics, small hand-drawn numbered badges or tiny stars/checkmarks—calm and uncluttered.
```

### Step 5: Visual Quality Check & Delivery (Mandatory)
1. Open the returned image with `read_file` and verify all 5 criteria:
   - **Text & language**: Matches selected language (`ko`, `en`, `ko+en`); zero typos or garbled strokes; exact numbers; crisp contrast.
   - **Layout & whitespace**: Matches archetype with clear focal anchor and 20–25% breathing room.
   - **Color & dry-media fidelity**: Matches theme with matte paper/pencil/chalk grain.
   - **Icons & balance**: Every icon matches its label with zero overlap.
   - **Connectors**: Every arrow or divider links the exact right nodes.
2. If any defect appears, run **one targeted refinement pass** via `image-generator` and re-verify with `read_file`.
3. If the user requested a specific workspace file path and `image-generator` saved to the artifact directory, copy the verified image to the requested path.
