#!/usr/bin/env python3
"""study-deck-html assembler (Python stdlib only).

Injects slides.html + custom.js (and optional custom.css) into assets/skeleton.html
so agents never have to read or rewrite the full skeleton HTML. Automatically runs
check_deck.py after building unless --no-check is passed.

Usage:
  python build_deck.py --out <output.html> --title "<Deck Title>" \
      --slides <slides.html> --custom <custom.js> \
      [--short "<Short Title>"] [--style <custom.css>] [--no-check]
"""
import argparse
import html as html_lib
import os
import re
import subprocess
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPT_DIR)
SKELETON = os.path.join(SKILL_DIR, "assets", "skeleton.html")
CHECKER = os.path.join(SCRIPT_DIR, "check_deck.py")

SLIDES_START = "<!-- ============== SLIDES GO HERE ============== -->"
SLIDES_END = "<!-- ============== END SLIDES ============== -->"


def main():
    p = argparse.ArgumentParser(description="Assemble a study-deck-html deck without rewriting skeleton.html")
    p.add_argument("--out", required=True, help="Output HTML path (parent directories created automatically)")
    p.add_argument("--title", required=True, help="HTML <title>")
    p.add_argument("--short", default="", help="Top-bar short title (defaults to --title)")
    p.add_argument("--slides", required=True, help="HTML fragment containing <section class=\"slide\"> elements")
    p.add_argument("--custom", required=True, help="JS code for #deck-custom (without <script> tags)")
    p.add_argument("--style", default="", help="Optional custom CSS file (injected as <style id=\"deck-custom-style\">)")
    p.add_argument("--no-check", action="store_true", help="Skip post-build check_deck.py validation")
    args = p.parse_args()

    with open(SKELETON, encoding="utf-8") as f:
        doc = f.read()
    with open(args.slides, encoding="utf-8") as f:
        slides_html = f.read().strip()
    with open(args.custom, encoding="utf-8") as f:
        custom_js = f.read().strip()

    # Strip accidental wrapping <script> tags
    custom_js = re.sub(r"^\s*<script[^>]*>\s*", "", custom_js, flags=re.I)
    custom_js = re.sub(r"\s*</script>\s*$", "", custom_js, flags=re.I)

    title_esc = html_lib.escape(args.title.strip())
    short_esc = html_lib.escape((args.short or args.title).strip())

    # 1. Replace <title> and top-bar short title
    doc, n1 = re.subn(r"<title>.*?</title>", lambda _: f"<title>{title_esc}</title>", doc, count=1, flags=re.S)
    doc, n2 = re.subn(
        r'(<span class="brand-text">).*?(</span>)',
        lambda m: m.group(1) + short_esc + m.group(2),
        doc, count=1, flags=re.S
    )
    if n1 != 1 or n2 != 1:
        sys.exit(f"[ERROR] Failed to match skeleton title anchors (title={n1}, brand={n2})")

    # 2. Optional custom CSS (never modifies #deck-style)
    if args.style:
        with open(args.style, encoding="utf-8") as f:
            custom_css = f.read().strip()
        custom_css = re.sub(r"^\s*<style[^>]*>\s*", "", custom_css, flags=re.I)
        custom_css = re.sub(r"\s*</style>\s*$", "", custom_css, flags=re.I)
        if custom_css:
            doc = doc.replace("</head>", f'<style id="deck-custom-style">\n{custom_css}\n</style>\n</head>', 1)

    # 3. Replace SLIDES block (ensure first slide carries `active` to prevent blank first frame)
    if not re.search(r'<section\s+class="[^"]*\bactive\b[^"]*"', slides_html):
        slides_html = re.sub(
            r'(<section\s+class="slide\b)([^"]*")',
            r'\1 active\2',
            slides_html, count=1
        )
    i1, i2 = doc.find(SLIDES_START), doc.find(SLIDES_END)
    if i1 < 0 or i2 < 0 or i2 <= i1:
        sys.exit("[ERROR] Skeleton SLIDES markers missing or out of order")
    doc = doc[:i1 + len(SLIDES_START)] + "\n" + slides_html + "\n  " + doc[i2:]

    # 4. Replace #deck-custom script body
    doc, n3 = re.subn(
        r'(<script id="deck-custom">).*?(</script>)',
        lambda m: m.group(1) + "\n" + custom_js + "\n" + m.group(2),
        doc, count=1, flags=re.S
    )
    if n3 != 1:
        sys.exit("[ERROR] Failed to match skeleton #deck-custom anchor")

    out_path = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp_path = out_path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    os.replace(tmp_path, out_path)
    print(f"[BUILD] Assembled: {out_path} ({len(doc.encode('utf-8'))} bytes)")

    if not args.no_check and os.path.exists(CHECKER):
        print("")
        r = subprocess.run([sys.executable, CHECKER, out_path])
        return r.returncode
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
