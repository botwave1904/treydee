#!/usr/bin/env python3
"""Add what Chrome's PDF printer cannot: a clickable outline and page numbers.

Chrome renders the design faithfully but emits no /Outlines and supports no
@page margin boxes, so a 14-page manual has no bookmarks and no folios.
WeasyPrint does both natively but drops the panel styling, so we keep Chrome
for fidelity and bolt the navigation on here.

Headings are read from the HTML source (h2 text), then matched to pages by
searching the extracted text of each page. Usage: postprocess.py <doc-stem>...
"""
import io, re, sys, pathlib
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

D = pathlib.Path(__file__).resolve().parent

def headings(html_path):
    s = html_path.read_text()
    out = []
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', s, re.S):
        raw = m.group(1)
        kicker = re.search(r'<span class="n">(.*?)</span>', raw, re.S)
        title = re.sub(r'<span class="n">.*?</span>', '', raw, flags=re.S)
        title = re.sub(r'<[^>]+>', '', title)
        title = re.sub(r'\s+', ' ', title).strip()
        k = re.sub(r'<[^>]+>', '', kicker.group(1)).strip() if kicker else ''
        out.append((f"{k} — {title}" if k else title, title))
    return out

def stamp(n, total):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    c.setFont("Helvetica", 7.5)
    c.setFillColorRGB(0.47, 0.51, 0.56)
    c.drawCentredString(letter[0] / 2, 26, f"{n} / {total}")
    c.save(); buf.seek(0)
    return PdfReader(buf).pages[0]

def process(stem):
    src  = D / "pdf" / f"{stem}.pdf"
    html = D / "html" / f"{stem}.html"
    if not src.exists():
        print(f"  !! {stem}: no pdf"); return
    reader = PdfReader(str(src))
    total  = len(reader.pages)

    page_text = []
    for p in reader.pages:
        try: page_text.append(re.sub(r"\s+", " ", p.extract_text() or ""))
        except Exception: page_text.append("")

    # pypdf 7 requires pages be owned by the writer before merging onto them.
    writer = PdfWriter(clone_from=str(src))
    for i, page in enumerate(writer.pages, start=1):
        if i > 1:                       # no folio on the cover
            page.merge_page(stamp(i, total))

    added = 0
    if html.exists():
        used = set()
        for label, title in headings(html):
            needle = re.sub(r"\s+", " ", title)[:40]
            for idx, txt in enumerate(page_text):
                if idx in used: continue
                if needle and needle in txt:
                    writer.add_outline_item(title=label, page_number=idx)
                    used.add(idx); added += 1
                    break

    # the reportlab overlay merge inflates streams ~3x; claw it back
    for page in writer.pages:
        try: page.compress_content_streams()
        except Exception: pass
    try: writer.compress_identical_objects()
    except Exception: pass

    out = D / "pdf" / f"{stem}.pdf"
    with open(out, "wb") as fh:
        writer.write(fh)
    print(f"  {stem:28} {total:>2} pages · {added} bookmarks · folios stamped")

for stem in sys.argv[1:]:
    process(stem)
