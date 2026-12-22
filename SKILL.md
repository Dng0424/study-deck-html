---
name: study-deck-html
description: "Turn lecture notes, papers, handouts, or any topic into a single-file, PPT-style interactive HTML study deck designed to work alongside any AI assistant (ChatGPT, Claude, Gemini, DeepSeek, etc.). Features real selectable KaTeX math (copy clean LaTeX / selection Ask AI), Light/Sepia/Dark themes, lossless font scaling, Slide/Scroll dual layouts, bilingual UI toggle (ENG / 中文), syntax-highlighted code blocks, per-slide notes, anti-spoonfeeding AI Tutor copy menu, HiDPI interactive widgets, collapsible self-checks, and Obsidian-ready Markdown review export. Triggers: 做成互动学习HTML / 做成HTML课件 / 做成PPT一样的HTML / 网页版PPT / 交互式复习页 / 翻页学习HTML / interactive study deck / HTML slides / study-deck-html."
---

# study-deck-html · Interactive HTML Study Deck (v2 · OSS Edition)

> **Path discipline**: Resolve all skill assets (`assets/skeleton.html`, `reference/widget-cookbook.md`, `scripts/build_deck.py`, `scripts/check_deck.py`) relative to this `SKILL.md`'s directory (`SKILL_DIR`). Never look for skeleton files in the current working directory (CWD).

---

## 1 · Core Design Principles

- **Works with any AI assistant / side panel (`780px–1050px` split-screen friendly)**:
  - All math is real KaTeX text with a native `copy` event interceptor restoring clean LaTeX.
  - **Four Q&A entry points**: ① Select any text/formula for the floating `✦ 问 AI / Ask AI` + `Copy LaTeX` bar; ② Hover formulas/quizzes for `✦ Ask AI`; ③ Code block header buttons `Copy / ✦ Ask AI`; ④ Top-bar **`AI Tutor` copy menu** with 5 modes (*Quiz Me*, *Critique My Explanation*, *Intuition / Analogy*, *Fill-in Coding Drill*, *Copy Slide Only*).
- **Anti-spoonfeeding active recall**:
  - Do **not** use blurred/hidden fill-in-the-blank overlays (`.recall-target` / `.code-blank` are deprecated and flagged by the checker).
  - Use `<details class="think-box">` ("Pause 5 seconds: …?") accordions, self-check quizzes with minimal hint first → reference answer + `✓ Got it / ↻ Review`, Socratic AI Tutor prompts, and a final 15-minute offline checklist.
- **First-principles & engineering intuition**:
  - For technical/ML/math/algorithm decks, include `.callout.ctrl` ("Intuition / Analogy") connecting formulas to geometry, physical systems, control intuition, or low-level memory/data layout.
- **Modern reader experience & bilingual UI (`中文 / ENG`)**:
  - Built-in **Light / Sepia / Dark** themes (flash-free boot, `?theme=dark`), **80%–130% lossless font scaling**, **Slides ⇄ Continuous Scroll** dual layouts, clickable segmented progress bar, searchable & filterable grouped TOC.
  - Built-in **`中文 / ENG` UI toggle** in the top bar (shortcut `L`), inside the `Aa` view menu, and via `?lang=en` / `?lang=zh`. Switches all UI labels, shortcuts help, AI Tutor prompts, and Markdown review exports. (Slide body content remains in the language you author.)
  - Per-slide notes (`N`), active study timer, auto-resume position, and one-click copy / download **Markdown review export** (Obsidian-ready).

---

## 2 · Seven Hard Rules

1. **No formula images**: Render all math with **KaTeX real text** (`$...$` / `$$...$$`). Never embed formula screenshots or Base64 PNGs.
2. **Use CSS tokens & `palette()` only (no inline `font-size` or hardcoded hex colors)**:
   - Font sizes are driven by skeleton CSS variables × `--scale`. Never write inline `style="font-size:..."` inside slides.
   - Use `var(--teal)`, `var(--coral)`, etc. in HTML/CSS and `const P = palette()` in Canvas JS so all 3 themes stay legible.
3. **Concise slides & split-screen safety**:
   - Keep each knowledge card to **≤ 3 bullets** (short, scannable phrases); prefer `.formula-hero` + `.callout.key` + `.callout.pit`. Use `.span-2` for wide multi-step derivations.
   - Write code blocks as `<pre class="code-box" data-lang="py" data-hl="3-4">plain text</pre>` (auto-highlighted with line numbers and header buttons). Never inject HTML tags inside `<pre>`. Aim for ≤ 12 lines and ≤ 56 chars per line.
   - Never use deprecated `recall-target` or `code-blank`.
4. **Never modify the core engine or base styles**:
   - Keep `<script id="deck-prefs-boot">`, `<style id="deck-style">`, and `<script id="deck-engine">` verbatim from `SKILL_DIR/assets/skeleton.html`.
   - If extra CSS is strictly needed, pass `--style custom.css` to `build_deck.py` (uses `<style id="deck-custom-style">`, `var(--*)` colors only).
5. **Verify math & code before writing**:
   - When terminal access is available, verify formulas, quiz answers, and numerical curves with `python` (`sympy` / `numpy` / `torch`, or stdlib `math`).
   - If no terminal is available, explicitly note that numeric verification was skipped so the user can double-check key values.
6. **Optional question-bank integration**:
   - If the user maintains a local error log or question bank and grants access, real review items can be pulled into quiz slides with their item ID in `tag`.
7. **Final slide offline checklist + mandatory static check**:
   - Keep `#slide-review` with 3 concrete 15-minute offline verification tasks.
   - Run `scripts/check_deck.py` until it reports `0 ERROR` before delivery.

---

## 3 · Five-Step Workflow

### Step 1 · Analyze Material & Plan Slide Outline
- Choose the deck pattern:
  - **Exam Sprint / Cheat Sheet** (math, science, CS fundamentals): Cover → Roadmap (`.link-tile[data-target]`) → Core formulas & pitfalls (`.formula-hero` + `.callout.pit` + `.tbl`) → 2–4 intuition widgets → 6–12 grouped self-check quizzes → Offline check & review export.
  - **Concept / Paper / Algorithm Deep Dive** (PyTorch, Transformer, RL, systems): Cover → Motivation & pain point → Core mechanism (symbol table + tensor `shape` stepper) → `.callout.ctrl` intuition/analogy → 1–3 interactive widgets + annotated code cards (`data-hl` + `details.think-box`) → Edge cases & pitfalls → 3–6 quiz items → Offline check & review export.
- If the scope is vague or very broad, confirm a short outline first; otherwise build directly.

### Step 2 · Pick Built-in Components & Interactive Micro-templates
- Read `SKILL_DIR/reference/widget-cookbook.md`.
- Keep interactive slides focused (**2–5 high-value widgets**).
- All Canvas drawing must use `setupCanvas(canvas, cssHeight)` + `const P = palette()` and register on `onSlideEnter[slideId]`.

### Step 3 · Assemble HTML via `build_deck.py` (Do NOT rewrite the skeleton)
> **Token rule**: Do **not** read the entire `assets/skeleton.html` or re-emit it from scratch. Write only small fragment files and inject them with `scripts/build_deck.py`.

1. Write two small temporary files (e.g. inside `scratch/` or a temp directory):
   - `slides.html`: all `<section class="slide" id="..." data-title="..." data-section="...">...</section>` (including `slide-cover` and `slide-review` with 3 concrete checklist items).
   - `custom.js`: JS body without `<script>` tags, defining a unique `window.STORAGE_KEY`, `window.DECK_TITLE`, `QUIZ_DATA`, `STAT_MAP`, widget handlers (call `renderMathIn(el)` after injecting math HTML), and `document.addEventListener('DOMContentLoaded', () => bootDeck({ quiz: QUIZ_DATA, stats: STAT_MAP }));`.
   - Optional: `custom.css` (using `var(--*)` tokens only).
2. Run the builder (it automatically calls `check_deck.py`):
   ```bash
   python "<SKILL_DIR>/scripts/build_deck.py" \
     --out "<output.html>" \
     --title "<Deck Title>" \
     --short "<Topbar Short Title>" \
     --slides "<slides.html>" \
     --custom "<custom.js>"
   ```
   Pass `--style "<custom.css>"` only when custom styles are needed.
3. Clean up temporary fragment files after the build passes.

### Step 4 · Static Validation
- Confirm `check_deck.py` exits with `0` (`0 ERROR`). Review any `[WARN]` items.
- Re-run standalone if the output HTML is edited afterward:
  ```bash
  python "<SKILL_DIR>/scripts/check_deck.py" "<output.html>"
  ```
- Skip automated headless-browser screenshots by default; only inspect visually if the user asks or a rendering issue is reported.

### Step 5 · Output Path & Delivery
1. If the user specifies an output path, use it.
2. Otherwise save to `<source-dir>/output/<topic>-study-deck.html` (or inside the current workspace).
3. In the final reply, provide a clickable link to the HTML file, a brief slide outline table, the interactive widget list, and a 1-line usage tip (e.g., use `L` to toggle `中文 / ENG`, select any formula/text to click `✦ Ask AI`, press `S` to bookmark, `N` for notes, and export Markdown on the final slide).
