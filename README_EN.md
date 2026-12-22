# study-deck-html

English | [中文](README.md)

An open-source **Agent Skill** that turns lecture notes, papers, handouts, or any topic into a **single-file, PPT-style interactive HTML study deck** designed to work alongside **any AI assistant** (ChatGPT, Claude, Gemini, DeepSeek, Copilot, etc.).

> **Recommended setup**: Open the deck in **Chrome** with the **Gemini side panel** (or any AI sidebar extension). You can quote selected text/formulas directly and ask follow-up questions in the side panel without switching tabs.

![Chrome + AI side panel example](assets/preview-chrome-sidebar.jpg)

### Included Demo (Deep Learning · English)

Explore **`Transformers & Scaled Dot-Product Attention`** — an 8-slide interactive deck with 3 labs (live Softmax saturation & Jacobian Canvas, Multi-Head tensor shape stepper, Manual SDPA vs. FlashAttention tabs) and 5 diagnostic quizzes:

- **Built deck**: [`demo/index.html`](demo/index.html) (live via GitHub Pages once enabled: `https://dng0424.github.io/study-deck-html/demo/`)
- **Source fragments**: [`demo/slides.html`](demo/slides.html) · [`demo/custom.js`](demo/custom.js)

---

## Key Features

- **Skeleton + Injection + Static Check Pipeline**  
  Instead of letting an LLM rewrite a huge HTML file from scratch (wasteful on tokens and error-prone), the agent only writes a small `slides.html` fragment and `custom.js`. `scripts/build_deck.py` injects them into `assets/skeleton.html` and automatically runs `scripts/check_deck.py` (engine integrity, placeholder checks, dead `data-target` links, hardcoded canvas colors, inline `font-size`, and optional JS syntax checking).
- **Selectable KaTeX Math & Selection Ask**  
  All equations are real KaTeX text with a native `copy` event interceptor that restores clean LaTeX. Selecting any text or formula pops up a floating **`✦ Ask AI / Copy LaTeX`** bar.
- **Anti-Spoonfeeding AI Tutor Menu**  
  Includes 4 Socratic prompt templates (*Quiz Me*, *Critique My Explanation*, *Intuition / Analogy*, *Fill-in Coding Drill*) plus *Copy Slide Only* — works with any AI chat or side panel.
- **Bilingual UI Toggle (`ENG / 中文`)**  
  One-click toggle in the top bar (shortcut: `L`) or inside the `Aa` view menu, plus `?lang=en` / `?lang=zh` URL override. Switches all UI chrome, shortcuts help, AI prompts, and Markdown review exports between English and Chinese.
- **Modern Reader Experience**  
  - Three themes: Light / Sepia / Dark (flash-free boot, supports `?theme=dark`)
  - Lossless font scaling (`80%–130%`)
  - Dual layouts: **Slide-by-Slide ⇄ Continuous Scroll**
  - Searchable, filterable grouped TOC (*All / ★ Bookmarks / ↻ Review*)
  - Per-slide notes (`N` key) with one-click *Ask AI with Note*
  - Final slide offline checklist + one-click copy / download Markdown review export (Obsidian-ready)

---

## Repository Structure

```text
study-deck-html/
├── SKILL.md                    # Main Agent Skill instructions
├── assets/
│   └── skeleton.html           # Core engine & 3-theme bilingual skeleton
├── reference/
│   └── widget-cookbook.md      # Built-in UI components & 3 interactive templates
├── scripts/
│   ├── build_deck.py           # Fragment injection builder (auto-runs checker)
│   └── check_deck.py           # Pre-delivery static validator
├── README.md
├── README_EN.md
└── LICENSE
```

---

## Requirements

- **Python 3** (standard library only, no pip packages required)
- **Node.js** *(optional)*: if available, `check_deck.py` also runs `node --check` on `custom.js`
- **KaTeX**: loaded via multi-CDN fallback (jsDelivr / unpkg / cdnjs / staticfile). When offline, formulas remain readable and copyable as raw LaTeX.

---

## Quick Start

### 1. Install as an Agent Skill

Place this folder in your agent's skills directory (for example `~/.claude/skills/` or equivalent for your client), then ask:

> Turn these notes into an interactive HTML study deck.

### 2. Build & Validate Manually

```bash
python scripts/build_deck.py \
  --out output/my-deck.html \
  --title "Topic Title" \
  --short "Short Title" \
  --slides slides.html \
  --custom custom.js
```

Run the static checker standalone:

```bash
python scripts/check_deck.py output/my-deck.html
```

---

## Customization

- Edit the analogy framing in `SKILL.md` to fit your domain (physics, control theory, economics, systems engineering, etc.).
- Note: the built-in `ENG / 中文` toggle switches all deck UI, menus, help, AI prompts, and review exports. Slide body content stays in the language authored by the deck creator.

---

## License

[MIT License](LICENSE)
