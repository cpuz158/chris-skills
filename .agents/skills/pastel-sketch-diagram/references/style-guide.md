# Pastel Sketch Diagram — Style Guide

Reference details for keeping every generated diagram visually cohesive with an authentic **colored-pencil & chalk-pastel sketchnote** aesthetic while giving complete freedom over hue, saturation, harmony, and paper ground.

---

## 1. Open Color Theme System

Do **not** confine diagrams to a handful of fixed presets. Any color world—from airy sakura pastels to vivid citrus colored-pencil, warm kraft earth tones, monochrome ink-plus-spot, or luminous chalk on dark chalkboard—works as long as it obeys the dry-media texture and text-contrast invariants.

### Priority Rule: Honor User Color Requests First
When the user asks for specific colors, hex codes, moods, seasons, or brand palettes (e.g., "에메랄드와 골드", "다크 칠판 스타일", "말차 라떼", "네이비 블루프린트", `#005F73` + `#EE9B00`), build the theme directly around their request. Translate digital hex codes into matte colored-pencil or chalk-pastel pigment equivalents while keeping the requested hue identity intact.

### Axis A: Paper Canvas & Ink Ground Pairs (User Selects Light vs. Dark First)
Never pick randomly between Light and Dark grounds. Ask the user to choose **Light** or **Dark** via `ask_question` whenever their request does not already specify a background mode. Always pair Light papers with dark ink and Dark papers with luminous light ink for crisp legibility.

| Mode | Ground Family | Paper Canvas Options | Matching Ink / Outlines | Inner Card / Label Surface |
| :--- | :--- | :--- | :--- | :--- |
| **Light** | **Classic Light** | Warm Cream (`#FAF6EE`), Crisp Ivory (`#FBF9F4`), Pure Sketch White (`#F8F8F6`) | Charcoal Graphite (`#2C2C2C`) or Deep Ink (`#222428`) | Warm White (`#FDFBF7`) or Soft Ivory (`#FBF8F1`) |
| **Light** | **Tinted Pastel Paper** | Pale Blush (`#FAF2EF`), Cool Mist (`#F2F6FA`), Soft Mint Paper (`#F2F8F4`), Lavender Fog (`#F5F2FA`), Butter Paper (`#FBF7E8`) | Charcoal (`#2C2C2C`), Deep Navy (`#233044`), or Plum Charcoal (`#35293A`) | Pure Warm White (`#FDFCF9`) |
| **Light** | **Organic Kraft & Sand** | Warm Kraft (`#EFE4D2`), Oatmeal Paper (`#EDE6DA`), Soft Linen (`#F2ECE1`) | Deep Espresso (`#2E221B`) or Dark Walnut (`#362921`) | Cream Card (`#FAF5EB`) or Unfilled Open Paper |
| **Dark** | **Dark Chalkboard & Blueprint** | Slate Chalkboard (`#232B32`), Deep Blueprint Navy (`#1A273B`), Charcoal Matte (`#252528`), Deep Forest Slate (`#1E2D28`) | Chalk White (`#F4F1EA`) or Soft Cream Chalk (`#EDE8DC`) | Subtle Translucent Dark Tint (`#2D3741` / `#22334D`) with crisp chalk border |

### Axis B: Color Harmony Recipes (Pick Any)
Compose 2–5 colors intentionally instead of random mixing:

1. **Monochrome Tonal**: 1 hue family across 3–4 lightness steps (e.g., Deep Cobalt `#4A78B5`, Sky `#8EB6E6`, Ice Blue `#C9E0F7`, Slate Ink `#223044`). Clean, editorial, modern.
2. **Analogous Flow**: 3–4 adjacent hues on the color wheel (e.g., Sunset: Coral → Apricot → Marigold → Honey; Ocean: Deep Teal → Turquoise → Seafoam → Mint; Berry: Plum → Rose → Blush → Peach).
3. **Complementary / Split-Complementary**: 1 dominant hue + 1 opposite accent for high-energy contrast (e.g., Indigo + Marigold; Forest Green + Terracotta; Teal + Coral; Plum + Citrus Lemon).
4. **Triadic / Tetradic Multi-Category**: 3–4 evenly spaced hues across the 360° wheel when 3–4 distinct categories need instant visual separation (e.g., Cobalt + Marigold + Coral + Mint).
5. **Single Spot Accent**: 80% neutral ink/paper sketch + 1 vivid colored-pencil spotlight hue (e.g., Charcoal & Kraft + Persimmon Red `#E05A47`, or Navy Ink + Electric Citrus `#F2C14E`).
6. **Natural / Material Inspired**: Pull directly from real-world palettes (e.g., Matcha & Espresso, Autumn Maple, Sea Glass, Vintage Botanical, Terracotta Pottery, Sakura & Sky, Midnight Neon Chalk).

### Axis C: Pigment Richness Profiles
Choose how vivid or delicate the dry-media pigments should feel:

- **Airy Soft Pastel**: Low-to-medium saturation, powdery chalk washes, gentle editorial calm.
- **Rich Colored-Pencil (Vibrant Dry Media)**: Medium-to-high saturation with visible wax/oil colored-pencil layering (Faber-Castell Polychromos / Prismacolor feel)—lively and expressive, yet still matte and organic.
- **Luminous Chalk-on-Dark**: Bright pastel chalk strokes glowing softly against dark matte chalkboard or blueprint paper.

### Inspiration Seed Library (12 Starting Points — Filtered by Light / Dark Mode)
Use any seed matching the user's chosen `Light` or `Dark` mode as-is, swap individual hues, or invent an entirely new palette from Axes A–C:

| Seed Theme | Mode | Ground | Palette Colors | Vibe / Good For |
| :--- | :--- | :--- | :--- | :--- |
| **1. Sakura & Sky** | Light | Pale Blush (`#FAF2EF`) | Sakura Pink (`#F4B6C2`), Sky Blue (`#A3CCF0`), Cream Yellow (`#F8E5A8`), Soft Berry (`#C87A96`) | Spring, product stories, friendly explainers |
| **2. Matcha & Espresso** | Light | Warm Kraft (`#EFE4D2`) | Matcha Green (`#88AE83`), Oat Cream (`#E9D8BE`), Persimmon (`#DF7A57`), Deep Moss (`#4F6F52`) | Calm strategy, wellness, architecture notes |
| **3. Citrus Pop** | Light | Crisp Ivory (`#FBF9F4`) | Tangerine (`#F69D5C`), Lemon Zest (`#F7DC6F`), Lime Mint (`#9ED99E`), Sky Cyan (`#8CCAE8`) | Energetic workflows, growth, launches |
| **4. Nordic Glacier** | Light | Cool Mist (`#F2F6FA`) | Glacier Blue (`#8FB8DE`), Nordic Teal (`#73B2B5`), Frost Lavender (`#C4C3E3`), Warm Sand (`#E8D5B7`) | Cloud, data engineering, minimal tech |
| **5. Terracotta & Ochre** | Light | Oatmeal (`#EDE6DA`) | Terracotta (`#D97D54`), Marigold Ochre (`#E5B45B`), Olive Sage (`#8FA57A`), Clay Rose (`#C98C88`) | Roadmaps, retrospectives, warm editorial |
| **6. Berry & Cobalt** | Light | Soft Ivory (`#FBF9F4`) | Cobalt Pencil (`#5B84C4`), Raspberry (`#D66D8B`), Honey Gold (`#F0CA6E`), Pale Lilac (`#C9B8E6`) | Finance, markets, bold executive decks |
| **7. Forest & Gold** | Light | Soft Mint (`#F2F8F4`) | Pine Green (`#5A8F76`), Sage (`#9BC4A8`), Antique Gold (`#E6C068`), Warm Rust (`#D47D61`) | Sustainability, long-term investing, ops |
| **8. Lavender & Honey** | Light | Lavender Fog (`#F5F2FA`) | Soft Violet (`#A994D6`), Honey Butter (`#F5D680`), Dusty Coral (`#EE9E90`), Mint Mist (`#A3D6C7`) | AI/ML, agents, creative frameworks |
| **9. Monochrome Cobalt** | Light | Crisp Ivory (`#FBF9F4`) | Cobalt (`#4A78B5`), Cornflower (`#87AFE0`), Ice Blue (`#C5DCF5`), Apricot Spot (`#F2A679`) | Clean technical architecture, specs |
| **10. Ink & Vermilion Spot** | Light | Warm Cream (`#FAF6EE`) | Vermilion Pencil (`#E05A47`), Warm Gray Wash (`#D8D2C7`), Soft Slate (`#9BA8B4`) | Sharp comparisons, audits, key takeaways |
| **11. Chalkboard Mint & Coral** | Dark | Slate Chalkboard (`#232B32`) | Luminous Mint (`#98E2C6`), Chalk Lemon (`#F9E48E`), Coral Chalk (`#F6A6A6`), Sky Chalk (`#9AD1F5`) | Developer talks, dark-mode decks, coding |
| **12. Blueprint Indigo & Gold** | Dark | Deep Blueprint (`#1A273B`) | Chalk Cyan (`#89D2F5`), Warm Gold Chalk (`#F6CE72`), Soft Lavender (`#C9B6F2`), Chalk White (`#F4F1EA`) | System blueprints, infra, technical deep dives |

### Universal Guardrails (Apply to Every Theme)
- **Color Budget**: 2–5 harmonized colors per diagram (plus ground and ink). Assign clear roles (anchor, group, metric highlight) so color clarifies structure rather than creating rainbow clutter.
- **High Text Contrast**: Text ink must always stand out sharply against both the paper canvas and any card/badge fill behind it.
- **Dry-Media Integrity**: Keep all fills matte with subtle pencil grain or chalk texture. Never use glossy digital gradients, neon glow filters, or harsh 3D shading.

---

## 2. Visual Hierarchy & Anti-Clutter Rules (Breaking Out of "Boring Boxes")

To achieve publication-grade sketchnote quality instead of a plain boxed flowchart:
1. **3-Tier Typography Scale**:
   - **Hero Title** (top center, bold hand-lettered, optional 1-line subtitle beneath it)
   - **Section Headers / Key Callout Numbers** (medium-bold, anchored on pastel/chalk highlight strokes or banner pills)
   - **Concise Item Labels** (clean, short keywords: 2–5 words in English or 2–10 characters / max 2 short lines in Korean)
2. **Size Contrast & Focal Anchor**:
   - Every diagram must have **one clear visual focal point** (e.g., a larger centerpiece illustration, a bold hero metric badge, an iceberg/bridge/cycle metaphor, or an oversized Hero Bento card)—never make every card the exact same size and visual weight unless comparing equal peers.
3. **Sketchnote Finishing Details (Use Sparingly)**:
   - Gentle pastel or chalk highlighter swipes behind key terms or numbers
   - Small hand-drawn badges (`01`, `02`, `KEY`, `VS`, `★`)
   - Organic hand-drawn arrows, dotted connectors, and tiny sparkle/checkmark accents
   - **Generous breathing room**: maintain at least 20–25% clean paper whitespace so the eye flows effortlessly.

---

## 3. Texture & Rendering Presets

- **Balanced Editorial Sketchnote (Default)**:
  `subtle colored pencil grain and soft chalk pastel wash fills, crisp organic hand-drawn outlines, light drawing-paper tooth`
- **Rich Colored-Pencil Sketchbook**:
  `visible colored pencil hatching and rich matte pigment layering, warm textured sketchbook paper tooth, expressive hand-drawn ink linework`
- **Chalk-on-Dark Slate / Blueprint**:
  `soft luminous chalk pastel dust and colored chalk strokes on dark matte textured chalkboard paper, crisp hand-lettered white chalk outlines`

---

## 4. Icon & Metaphor Vocabulary (Simple 3–6 Stroke Line Icons)

| Concept | Recommended Hand-Drawn Icon |
| :--- | :--- |
| Growth / Earnings / Metrics | Rising line chart or bar chart with upward arrow |
| Drop / Volatility / Risk | Jagged downward trend line or small warning triangle |
| Cycle / Timing / Loop | Circular arrows or simple clock/calendar |
| Finance / ROI / Value | Balance scale, coin stack, or percentage badge |
| Policy / Safety / Defense | Shield with checkmark or umbrella |
| AI / Semiconductor / Tech | Microchip with pins, sparkle star, or friendly mini-bot |
| Cloud / Server / Infra | Soft cloud or stacked server bars |
| Search / Analysis / Insight | Magnifying glass or glowing lightbulb |
| Architecture / Layers / Data | Stacked horizontal layers or simple cylinder |
| Connection / Bridge / Flow | Arched bridge, linked nodes, or winding road |

---

## 5. Language & Typography Guardrails

Always confirm the diagram's text label language (`Korean`, `English`, or `Mixed Korean & English`) with the user via `ask_question` when unspecified in the request.

- **Korean (`ko`)**: Use `clean, highly legible neat Korean Hangul hand-lettered rounded sans-serif typography, crisp well-formed Hangul strokes`. Keep each card label under ~12 Korean characters (or split cleanly across 2 short lines). Preserve exact numbers, units, and tickers verbatim.
- **English (`en`)**: Use `clean, highly legible neat English hand-lettered rounded sans-serif typography` with crisp Title Case for headers and concise 2–5 word labels. Preserve acronyms (`AI`, `HBM`, `ROI`, `API`, `SQL`) exactly.
- **Mixed Korean & English (`ko+en`)**: Use `clean, highly legible neat Korean Hangul and English hand-lettered rounded sans-serif typography with balanced visual weight between Hangul and Latin letters`. Pair concise Korean labels with exact English technical terms, product names, acronyms, or short English headers (e.g., `"01. Pipeline 자동화"`, `"Vector DB 검색"`), keeping every node within 2 short lines.
- **Zero Garbled Micro-Text**: Never put tiny paragraph text inside illustrations. Represent secondary details with icons, short labels, or bold data callouts.
