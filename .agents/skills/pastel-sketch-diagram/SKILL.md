---
name: pastel-sketch-diagram
description: >-
  Converts technical documents, notes, market analyses, architectures, workflows,
  or concepts into publication-ready 16:9 hand-drawn colored-pencil and soft-pastel
  sketchnote infographics. Analyzes content structure, selects from 10 visual layout
  archetypes, asks the user to choose Light vs. Dark paper grounds and label
  language (Korean, English, or Mixed Korean & English) when unspecified, composes
  an open-ended color theme across any hue, harmony, or pigment richness, and
  generates clean diagrams with crisp icons and legible typography. Use whenever
  the user asks to draw, visualize, or illustrate a context as a pastel pencil
  sketch diagram or sketchnote infographic.
---

# Pastel Sketch Diagram (Sketchnote Infographic Engine)

Transform any user-provided context (architecture, market analysis, workflow, product summary, meeting notes, or concept) into a **publication-ready hand-drawn colored-pencil & soft-pastel sketchnote infographic**.

This skill separates **Information Structure (10 Layout Archetypes)** from **Visual Aesthetics (Open Composable Color Themes + Dry-Media Texture Presets)** so every diagram uses the strongest structure and any color world the topic or user calls for.

- Layout blueprints & selection matrix: [references/layouts.md](./references/layouts.md)
- Open color theme system, harmony recipes, paper/ink pairs & icon vocabulary: [references/style-guide.md](./references/style-guide.md)

---

## Core Principles

1. **Faithful Data, Zero Distortion**: Preserve key statistics, dates, tickers, and names verbatim from the source context. Strip any secrets/credentials if present.
2. **Structure Before Drawing**: Never dump raw prose into the image generator. Always analyze the underlying information pattern first (`cycle`, `paradox/iceberg`, `comparison`, `bridge`, `bento overview`, etc.).
3. **Break Out of Monotonous Boxes**: Every diagram needs a **clear visual focal point** (hero illustration, metaphor, size contrast, or highlighted callout number) and at least 20–25% clean textured paper whitespace.
4. **Open Color Freedom Within Dry-Media Craft**: Any hue family, saturation level (airy pastel to rich colored-pencil), harmony model (monochrome, analogous, complementary, triadic, spot-accent), or paper ground (light ivory, tinted paper, kraft, dark chalkboard/blueprint) is allowed as long as text contrast stays crisp and pigments render as authentic matte colored-pencil / chalk-pastel dry media.
5. **Raster Only & No Bitmap Text Patching**: Generate via the `image-generator` subagent. If rendered text has typos or garbled strokes, never patch pixels with code—refine the prompt and regenerate.

---

## Workflow

### Step 1: Analyze Content & Information Pattern (Do Not Skip)
Before designing, extract a compact mental/written blueprint from the user's context:
1. **Core Takeaway**: What is the single headline insight? (1 concise title + optional short subtitle)
2. **Data & Fact Anchors**: List exact numbers, dates, or key terms that must appear verbatim (e.g., `20조 증안펀드`, `12월 저점`, `영업이익률 80%`).
3. **Information Pattern**: Classify the content's structure:
   - Multi-topic overview → `bento-grid`
   - Sequential process/timeline → `linear-progression` or `winding-roadmap`
   - Central core + modules → `hub-spoke`
   - Contrast / A vs B / Before-After → `binary-comparison`
   - Surface vs. hidden causes / paradox → `iceberg`
   - Problem → Solution → `bridge`
   - Recurring loop / market cycle → `circular-flow`
   - Layered stack / tiers → `hierarchical-layers`
   - Overlapping concepts → `venn-diagram`
4. **Aspect & Requested Preferences**: Default aspect is **16:9 landscape** (switch to **9:16 portrait** or **1:1 square** if requested). Note whether the user already specified a **background mode** (Light/Dark) or **diagram label language** (Korean, English, or Mixed Korean & English); any unspecified item will be confirmed in Step 2.

### Step 2: Confirm Background Mode & Label Language, Then Select Layout × Color Theme
Read [references/layouts.md](./references/layouts.md) and [references/style-guide.md](./references/style-guide.md) to pair the best **Layout Archetype** with a **Color Theme**.

#### Mandatory Pre-Generation Choices (Background Mode & Label Language)
Never guess randomly between Light vs. Dark grounds, and never assume the diagram's text label language when the user has not stated it. Collect every missing choice in **a single `ask_question` call** (in the user's language) before generating:

1. **Background Mode (if unspecified)**:
   - Light background option (put first with `(Recommended)`): Classic Light (`Warm Cream`, `Crisp Ivory`), Tinted Pastel (`Pale Blush`, `Cool Mist`, `Soft Mint`, `Lavender Fog`), or Warm Kraft paper with dark ink.
   - Dark background option: Slate Chalkboard, Deep Blueprint Navy, Charcoal Matte, or Deep Forest Slate with luminous chalk ink.
2. **Diagram Text Label Language (if unspecified)**:
   - **한글 (Korean)**: Render titles, section headers, and labels in crisp Korean Hangul (keeping exact identifiers, tickers, or numbers verbatim only where required).
   - **영어 (English)**: Render all titles, section headers, and labels in concise English.
   - **한글 + 영어 혼용 (Mixed Korean & English)**: Combine natural Korean labels with English technical terms, acronyms, or short English headers/subtitles.
   - Place `(Recommended)` on the single option that best fits the user's source content (for example, `한글` or `한글 + 영어 혼용` for Korean technical notes, `English` for English notes).

- **Skip only what is already specified**:
  - If only one of the two is missing, ask **only** that missing question.
  - If the user already specified a light/dark ground (e.g., "라이트 배경", "다크 칠판", "블루프린트", "크래프트 용지", `#FAF6EE`, `#1A273B`) **and** a label language (e.g., "한글로", "영어로", "한영 혼용으로", "in English", "bilingual"), or explicitly delegated both ("배경이랑 언어는 알아서 골라줘"), skip `ask_question` and proceed immediately.

#### Color Theme Priority Order (Within the Chosen Background Mode)
1. **User-Specified Colors / Mood / Brand (Highest Priority)**: If the user names colors, hex codes, a mood, a season, or a brand (e.g., "matcha & espresso", "sakura monochrome", "cobalt blueprint", `#1D3557` + `#E63946`), honor it directly and adapt it into authentic colored-pencil / chalk-pastel pigment tones matching the chosen background mode.
2. **Free Composition Across 3 Axes**: Compose a fresh palette inside the user's chosen Light or Dark ground instead of repeating the same muted presets:
   - **Paper & Ink Ground (Axis A)**: Pick a paper/ink pair strictly from the chosen mode—Light (`Classic Light`, `Tinted Pastel`, or `Organic Kraft & Sand` with dark ink) **or** Dark (`Slate Chalkboard`, `Deep Blueprint Navy`, `Charcoal Matte`, or `Deep Forest Slate` with luminous chalk-white/cream ink).
   - **Color Harmony (Axis B)**: Pick a harmony matching the content structure—`Monochrome Tonal`, `Analogous`, `Complementary / Split-Complementary`, `Triadic / Tetradic`, `Botanical / Mineral Earth`, or `Single Spot Accent`.
   - **Pigment Richness (Axis C)**: Choose `Airy Soft Pastel` or `Rich Colored-Pencil` for Light grounds, or `Luminous Chalk-on-Dark` for Dark grounds.
3. **Inspiration Seed Library**: [references/style-guide.md](./references/style-guide.md) lists 12+ diverse seed palettes tagged by `Light` and `Dark` mode—mix, swap hues, or invent new combinations freely within the chosen mode.

- **Optional deeper exploration**: If the user explicitly asks to explore multiple visual directions, combine the Light/Dark choice with 2–3 distinct `Layout × Color Theme` proposals via `ask_question` before generating.

### Step 3: Build the Visual Hierarchy Spec
Compress the content into a clean, scannable sketchnote hierarchy:
- **Title + Optional Subtitle**: 1 punchy headline at top center (plus optional 1-line framing subtitle).
- **Focal Anchor**: Define 1 dominant visual centerpiece matching the chosen layout (e.g., central cycle ring, waterline iceberg, arched bridge, oversized hero bento card with bold metric).
- **Sections / Nodes**: 3–5 main visual groups max, with **2–3 short items** per group.
- **Color Role Assignment**: Assign 2–5 harmonized colors intentionally—1 primary anchor color, 1–3 distinct group colors, and 1 highlight accent for key metrics or callouts.
- **Strict Label Economy** (match the chosen label language):
  - **Korean (`ko`)**: **2–10 characters** (max 2 short lines per node). Avoid full prose sentences.
  - **English (`en`)**: **2–5 words** per node in crisp Title Case or concise phrases.
  - **Mixed Korean & English (`ko+en`)**: Keep Korean explanations short (**2–10 characters**) paired with exact English technical terms, acronyms, or concise English headers (e.g., `"01. API Gateway 연동"`, `"Auto Scaling 자동 확장"`), max 2 short lines per node.
- **Icon Pairing**: Assign 1 simple 3–6 stroke hand-drawn line icon per key item (from [references/style-guide.md](./references/style-guide.md)).

### Step 4: Generate the Image
Invoke the `image-generator` subagent using the structured prompt template below. Write all art-direction, layout geometry, and texture instructions in **English**, and wrap every exact rendered text label (Korean or English) in double quotes.

Save to the user's requested path, or to the artifact/workspace directory as appropriate.

#### Image Generation Prompt Template

```text
Create a clean, publication-ready <ASPECT_RATIO, default 16:9 widescreen> hand-drawn sketchnote infographic on <PAPER_TONE> textured drawing paper (<PAPER_HEX>).

Art Style & Texture:
- <PIGMENT_STYLE: e.g., Soft colored pencil and chalk pastel / Rich matte colored-pencil (Polychromos-style) and dry pastel / Luminous chalk pastel on dark matte paper> editorial sketchnote style: visible fine drawing-paper tooth/grain, authentic hand-shaded pigment washes, and organic colored-pencil or chalk stroke character.
- Crisp, slightly organic hand-drawn <INK_TONE> outlines (<INK_HEX>) with consistent medium stroke weight.
- Custom <THEME_NAME> color palette (<HARMONY_TYPE> harmony): <LIST_2_TO_5_NAMED_COLORS_WITH_HEX_AND_ROLES>, paired with <INNER_SURFACE_DESCRIPTION_AND_HEX> card/label surfaces, generous open paper breathing room (20-25%), and clear visual hierarchy.
- Charming 3-6 stroke hand-drawn line icons lightly shaded with matching colored-pencil or chalk accents.
- Clean, highly legible neat <TEXT_LANGUAGE_SPEC: Korean Hangul / English / Mixed Korean Hangul and English> hand-lettered rounded sans-serif typography in high-contrast <TEXT_INK_TONE> (<TEXT_INK_HEX>). Ensure every single character is crisp, well-formed, and 100% accurately spelled.
- Strictly 2D hand-drawn illustration filling the full frame edge-to-edge. No 3D renders, no photorealism, no glossy digital gradients, no drop shadows, no device frames, no cluttered background doodles.

Layout & Visual Hierarchy:
- Layout Archetype: <CHOSEN_LAYOUT from references/layouts.md — explicitly describe its spatial geometry, size contrast, and focal anchor>
- Top Center Title: "<TITLE>"
- Optional Subtitle (smaller muted <INK_TONE>): "<SUBTITLE>"
- Focal Visual Centerpiece: <Describe the dominant visual metaphor/hero element so the composition feels dynamic, NOT a flat row of identical boxes>
- Visual Sections & Nodes:
  - <Section 1 Name & Position> (<color_1_name> <color_1_hex> highlight/header):
    - Header / Badge: "<SECTION_1_HEADER>"
    - Item 1: [<icon> icon] "<LABEL_1>" (optional bold data callout: "<METRIC>")
    - Item 2: [<icon> icon] "<LABEL_2>"
  - <Section 2 ...>
  - <Section 3 ...>
- Connectors & Flow: <Explicitly state every hand-drawn arrow, curved flow, bridge arc, waterline, or dotted connector and what it links>
- Sketchnote Accents: Subtle pastel/chalk highlighter swipes behind key metrics, small hand-drawn numbered badges or tiny stars/checkmarks in matching palette tones—calm and uncluttered.
```

### Step 5: Visual Quality Check (Mandatory)
Once `image-generator` returns the saved image path:
1. Open the image with `read_file` to inspect it directly.
2. Verify all 5 criteria:
   - **Text legibility, language & spelling**: Matches the user's selected label language (`Korean`, `English`, or `Mixed Korean & English`); zero typos, missing strokes, or garbled Hangul/English characters; exact numbers preserved; high contrast against paper/card surface.
   - **Dynamic layout & hierarchy**: Matches the chosen layout archetype with a clear focal anchor and breathing room—not a cramped wall of identical boxes.
   - **Color theme & dry-media fidelity**: Reflects the chosen custom color theme accurately with authentic colored-pencil / chalk-pastel paper texture—no glossy digital gradients or sterile clip-art look.
   - **Icon & label balance**: Every icon matches its label and sits cleanly without overlapping text or borders.
   - **Connector accuracy**: Every arrow, curve, or divider points to the exact right element.
3. If any defect appears, run **one targeted refinement pass** via `image-generator` with a corrected prompt describing the exact fix, then re-verify with `read_file`.
