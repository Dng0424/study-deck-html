#!/usr/bin/env python3
"""study-deck-html static checker (Python stdlib only).

Usage: python check_deck.py <generated-deck.html>
Exit code: 0 = no errors (warnings allowed); 1 = errors found.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKELETON = os.path.join(SKILL_DIR, "assets", "skeleton.html")

errors, warns = [], []


def block(html, tag, bid):
    m = re.search(rf'<{tag}[^>]*\bid="{bid}"[^>]*>(.*?)</{tag}>', html, re.S)
    return m.group(1) if m else None


def norm(s):
    return "\n".join(line.rstrip() for line in s.replace("\r\n", "\n").strip().split("\n"))


def main(path):
    with open(path, encoding="utf-8") as f:
        html = f.read()
    with open(SKELETON, encoding="utf-8") as f:
        skel = f.read()

    # 1. Core engine / boot script / base styles must match skeleton verbatim
    for tag, bid, level in (("script", "deck-engine", errors), ("script", "deck-prefs-boot", errors), ("style", "deck-style", warns)):
        a, b = block(html, tag, bid), block(skel, tag, bid)
        if a is None:
            errors.append(f'Missing <{tag} id="{bid}">')
        elif norm(a) != norm(b):
            level.append(f'<{tag} id="{bid}"> differs from skeleton (do not edit core engine/styles; put overrides in <style id="deck-custom-style">)')

    # 2. Unreplaced placeholders / sample residue
    for m in re.finditer(r"<!--\s*REPLACE[^>]*-->", html):
        errors.append(f"Unreplaced placeholder: {m.group(0)[:60]}")
    sk = re.search(r"STORAGE_KEY\s*=\s*['\"]([^'\"]+)['\"]", html)
    if not sk or "REPLACE" in sk.group(1) or sk.group(1).startswith("study_deck_default"):
        errors.append("STORAGE_KEY must be set to a unique value for this deck")
    for s in ("示例知识页", "示例学习课件", "核心直觉一句话"):
        if s in html:
            warns.append(f"Possible sample residue found: {s}")

    # 3. Deprecated overlay-recall classes
    for s in ("recall-target", "code-blank", "toggleRecall", "recall-mode"):
        if s in html:
            errors.append(f"Deprecated recall-overlay identifier found: {s}")

    # 4. Formula images
    for m in re.finditer(r"<img\b[^>]*>", html, re.I):
        warns.append(f"Found <img> (confirm it is not a formula image; math must use KaTeX): {m.group(0)[:80]}")

    # 5. Slide structure
    stage = re.search(r'<main class="stage-wrap"[^>]*>(.*)</main>', html, re.S)
    stage_html = stage.group(1) if stage else html
    sections = re.findall(r'<section\s+class="slide[^"]*"([^>]*)>', stage_html)
    ids = []
    for attrs in sections:
        i = re.search(r'\bid="([^"]+)"', attrs)
        if not i:
            errors.append(f"Slide missing id: {attrs[:60]}")
            continue
        ids.append(i.group(1))
        if not re.search(r'\bdata-title="[^"]+"', attrs):
            errors.append(f"Slide #{i.group(1)} missing data-title")
    for k, v in Counter(ids).items():
        if v > 1:
            errors.append(f"Duplicate slide id: {k}")
    for t in re.findall(r'data-target="([^"]+)"', stage_html):
        if t not in ids:
            errors.append(f"data-target points to missing slide: {t}")
    if "slide-review" not in ids:
        errors.append("Missing final slide #slide-review (offline checklist & review export)")
    else:
        rv = re.search(r'id="slide-review".*?</section>', stage_html, re.S).group(0)
        items = re.findall(r'<label class="check-item">.*?<span>(.*?)</span>', rv, re.S)
        if len([x for x in items if re.sub(r"<!--.*?-->", "", x, flags=re.S).strip()]) < 3:
            errors.append("Final review slide must have at least 3 non-empty offline checklist items")

    # 6. Inline font-size inside slides
    for m in re.finditer(r'style="[^"]*font-size[^"]*"', stage_html):
        warns.append(f"Inline font-size in slide content (breaks unified scaling): {m.group(0)[:70]}")

    # 7. Custom script checks
    custom = block(html, "script", "deck-custom") or ""
    custom_code = re.sub(r"(?m)^\s*//.*$", "", custom)
    if not custom:
        errors.append('Missing <script id="deck-custom">')
    if "bootDeck(" not in custom:
        errors.append("deck-custom does not call bootDeck(...)")
    hexes = re.findall(r"(?:strokeStyle|fillStyle|shadowColor)\s*=\s*['\"](#[0-9a-fA-F]{3,8}|rgba?\([^)]*\))['\"]", custom)
    if hexes:
        warns.append(f"Hardcoded Canvas colors ({len(hexes)}); use palette() for theme support: {', '.join(sorted(set(hexes))[:5])}")
    qkeys = re.findall(r"['\"]([\w-]+)['\"]\s*:\s*\[\s*\{", custom)
    for k in qkeys:
        if f'id="{k}"' not in stage_html:
            errors.append(f"QUIZ_DATA container #{k} not found in HTML")
    qids = re.findall(r"\bid\s*:\s*['\"]([^'\"]+)['\"]", custom)
    for k, v in Counter(qids).items():
        if v > 1:
            errors.append(f"Duplicate quiz id: {k}")
    for m in re.finditer(r"onSlideEnter\[['\"]([^'\"]+)['\"]\]", custom_code):
        if m.group(1) not in ids:
            errors.append(f"onSlideEnter targets missing slide: {m.group(1)}")
    for m in re.finditer(r"getElementById\(['\"]([^'\"]+)['\"]\)", custom_code):
        if f'id="{m.group(1)}"' not in html:
            warns.append(f"deck-custom references missing element #{m.group(1)}")
    if ids and not re.search(r'<section\s+class="[^"]*\bactive\b[^"]*"', stage_html):
        warns.append("No slide has initial `active` class (build_deck.py adds it automatically)")
    bad_tex = re.findall(r"(?<!\\)\\(text\{|tau\b|theta\b|times\b|frac\{|forall\b|beta\b|nu\b|right\b|nabla\b|neg\b)", custom_code)
    if bad_tex:
        errors.append("deck-custom appears to contain unescaped LaTeX command(s) in JS strings (use \\\\): " + ", ".join(sorted(set(bad_tex))[:8]))

    # 8. JS syntax check (when node is installed)
    node = shutil.which("node")
    if node and custom:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
            tf.write(custom)
            tmp = tf.name
        try:
            r = subprocess.run([node, "--check", tmp], capture_output=True, text=True, encoding="utf-8", errors="replace")
            if r.returncode != 0:
                errors.append("deck-custom JS syntax error:\n" + (r.stderr or r.stdout).strip()[:600])
        finally:
            os.unlink(tmp)
    elif not node:
        warns.append("node not found; skipped JS syntax check")

    print(f"== study-deck-html check: {os.path.basename(path)} ==")
    print(f"slides: {len(ids)} | quizzes: {len(qids)}")
    for e in errors:
        print(f"[ERROR] {e}")
    for w in warns:
        print(f"[WARN]  {w}")
    if not errors and not warns:
        print("[OK] All checks passed")
    elif not errors:
        print(f"[OK] No errors, {len(warns)} warning(s) to review")
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main(sys.argv[1]))
