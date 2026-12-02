#!/usr/bin/env bash
# Rebuild every PDF from the HTML sources.
# Injects html/_print.css into each HTML file FIRST, because the CSS is inlined
# (Chrome's PDF renderer gets no network). Editing _print.css alone does nothing
# without this step - that mistake cost 28 wasted pages once already.
# Needs: google-chrome. Fonts are local (Fira Sans / Fira Mono), nothing is fetched.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
cd "$D"; mkdir -p pdf

python3 - "$D" <<'PY'
import pathlib, re, sys
D = pathlib.Path(sys.argv[1])
css = (D / "html/_print.css").read_text()
for f in sorted((D / "html").glob("*.html")):
    s = f.read_text()
    new, n = re.subn(r"<style>.*?</style>", "<style>\n" + css + "\n</style>", s, count=1, flags=re.S)
    if n != 1:
        print(f"  !! no <style> block in {f.name}, skipped"); continue
    if new != s:
        f.write_text(new); print(f"  css -> {f.name}")
PY

built=0
for f in html/*.html; do
  [ -e "$f" ] || continue
  b="$(basename "$f" .html)"; case "$b" in _*) continue;; esac
  google-chrome --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer \
    --virtual-time-budget=20000 --print-to-pdf="$D/pdf/${b}.pdf" "file://$D/$f" 2>/dev/null
  printf '  %-30s -> pdf/%s.pdf (%s KB)\n' "$b" "$b" "$(( $(stat -c%s "pdf/${b}.pdf") / 1024 ))"
  built=$((built+1))
done
stems=""
for f in html/*.html; do b="$(basename "$f" .html)"; case "$b" in _*) continue;; esac; stems="$stems $b"; done
echo "post-processing (outline + page numbers)..."
"$D/.venv/bin/python" "$D/postprocess.py" $stems
echo "built $built PDF(s) in $D/pdf"
