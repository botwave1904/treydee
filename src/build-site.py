#!/usr/bin/env python3
"""Generate the mobile-first course site from the print HTML sources.

The books are authored once (html/*.html, Letter-sized print CSS). This script
reuses their <body> content verbatim and re-wraps it in a screen shell with its
own stylesheet, a sticky bar, an in-page contents list and prev/next paging.

GitHub Pages note: Pages runs Jekyll, which drops files and folders whose names
start with an underscore. The stylesheet is therefore screen.css, not
_screen.css, and .nojekyll is written to the site root.
"""
import re, pathlib, html as _html

D    = pathlib.Path(__file__).resolve().parent
SITE = D / "site"

BOOKS = [
    ("01-start-here",        "Start Here",        "What the machine is doing, which printer for which job, and your first print."),
    ("02-big-manual",        "The Big Manual",    "Every setting worth knowing, calibration order, filaments, and what to do when a print goes wrong."),
    ("03-cheat-sheets",      "Cheat Sheets",      "Two pages to pin above the printer: filament table and symptom to fix."),
    ("04-parametric-design", "Parametric Design", "Models that resize themselves, and publishing a customiser on MakerWorld."),
    ("05-cyberbrick",       "CyberBrick",        "Making printed things move: Bambu Lab's solderless electronics, by part number."),
]

def body_of(stem):
    s = (D / "html" / f"{stem}.html").read_text()
    m = re.search(r"<body>(.*)</body>", s, re.S)
    return m.group(1).strip()

def strip_tags(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip()

def add_anchors(body):
    """Give every h2 a stable id and collect them for the contents list."""
    items = []
    def repl(m):
        attrs, inner = m.group(1), m.group(2)
        kicker = re.search(r'<span class="n">(.*?)</span>', inner, re.S)
        title  = strip_tags(re.sub(r'<span class="n">.*?</span>', '', inner, flags=re.S))
        k      = strip_tags(kicker.group(1)) if kicker else ""
        slug   = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48] or f"s{len(items)}"
        while slug in [i[0] for i in items]:
            slug += "x"
        items.append((slug, title, k))
        return f'<h2 id="{slug}"{attrs}>{inner}</h2>'
    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", repl, body, flags=re.S)
    return body, items

def shell(title, book_title, inner, head_extra="", home=False, desc="A workshop course in FDM 3D printing for the Bambu Lab A1 mini and FlashForge AD5X."):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#fbfbfc" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#13151a" media="(prefers-color-scheme: dark)">
<title>{_html.escape(title)}</title>
<meta name="description" content="{_html.escape(desc)}">
<meta property="og:title" content="{_html.escape(title)}">
<meta property="og:description" content="{_html.escape(desc)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="3D Printing Course">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;500;600;700&family=Fira+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="screen.css">
{head_extra}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><div class="in">
  {'<span class="home">3D Printing</span>' if home else '<a class="home" href="index.html">&#8592; Course</a>'}
  <span class="ttl">{_html.escape(book_title)}</span>
  <button type="button" id="th" aria-label="Switch between light and dark">Theme</button>
</div></header>
{inner}
<script>
(function(){{
  var r=document.documentElement, b=document.getElementById('th');
  try{{ var s=localStorage.getItem('t3d'); if(s) r.setAttribute('data-theme',s); }}catch(e){{}}
  b&&b.addEventListener('click',function(){{
    var cur=r.getAttribute('data-theme');
    if(!cur) cur = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    var nxt = cur==='dark' ? 'light' : 'dark';
    r.setAttribute('data-theme',nxt);
    try{{ localStorage.setItem('t3d',nxt); }}catch(e){{}}
  }});
}})();
</script>
</body>
</html>
"""

def build_book(i, stem, title, blurb):
    body, items = add_anchors(body_of(stem))
    toc = "".join(
        f'<li><a href="#{s}">{_html.escape(t)}</a></li>' for s, t, k in items
    )
    toc_block = (f'<details class="toc"><summary>Contents — {len(items)} sections</summary>'
                 f'<ol>{toc}</ol></details>') if items else ""

    prev_b = BOOKS[i-1] if i > 0 else None
    next_b = BOOKS[i+1] if i < len(BOOKS)-1 else None
    pl = (f'<a href="{prev_b[0]}.html">&#8592; <b>{_html.escape(prev_b[1])}</b></a>'
          if prev_b else '<a href="index.html">&#8592; <b>Course home</b></a>')
    nl = (f'<a href="{next_b[0]}.html"><b>{_html.escape(next_b[1])}</b> &#8594;</a>'
          if next_b else f'<a href="pdf/{stem}.pdf"><b>Download PDF</b></a>')

    inner = (f'<main class="wrap" id="main">{body}'
             f'<div class="pager">{pl}{nl}</div></main>')
    # drop the toc in right after the cover block
    inner = inner.replace("</div>\n", "</div>\n" + toc_block + "\n", 1) if toc_block else inner
    (SITE / f"{stem}.html").write_text(shell(f"{title} — 3D Printing Course", title, inner, desc=blurb))
    return len(items)

def build_index():
    cards = ""
    for i, (stem, title, blurb) in enumerate(BOOKS, start=1):
        cards += (f'<li><a class="bk" href="{stem}.html">'
                  f'<span class="n">Book {i}</span>'
                  f'<h2>{_html.escape(title)}</h2>'
                  f'<p>{_html.escape(blurb)}</p>'
                  f'<span class="meta">Read online &#183; PDF available</span>'
                  f'</a></li>')
    dls = "".join(
        f'<li><a href="pdf/{stem}.pdf"><b>{_html.escape(title)}</b> PDF</a></li>'
        for stem, title, _ in BOOKS)

    inner = f"""<main class="wrap" id="main">
<div class="hero">
  <p class="eyebrow">FDM &#183; workshop course</p>
  <h1>3D Printing, start to parametric</h1>
  <p class="sub">A four-book course written against two specific machines. Every number here was checked against the vendor specs or measured on the bench, and every line of OpenSCAD was rendered before it was printed.</p>
  <div class="rigs">
    <span><b>Bambu Lab A1 mini</b> &#183; 180&#179; &#183; bed 80 &#176;C</span>
    <span><b>FlashForge AD5X</b> &#183; 220&#179; &#183; bed 110 &#176;C</span>
  </div>
</div>

<div class="box warn">
  <span class="tag">The limit that decides everything</span>
  <p>The A1 mini's bed stops at <b>80 &#176;C</b>. ABS, ASA, polycarbonate and nylon all need 90&#8211;110 &#176;C to stay stuck down, so they are impossible on that machine &#8212; no setting changes it. That single number sorts most of what follows.</p>
</div>

<ul class="booklist">{cards}</ul>

<h2 id="downloads">Download</h2>
<p class="lede">Print Book 3 double-sided and pin it above the printer.</p>
<ul class="dlgrid">{dls}</ul>

<h2 id="source">Source files</h2>
<ul>
  <li><a href="specs/printers.yaml">specs/printers.yaml</a> &#8212; the number authority. Printer limits, filament temperatures and design clearances, each row carrying its source and the date checked.</li>
  <li><a href="scad/">scad/</a> &#8212; three OpenSCAD files. Every one rendered to a manifold STL before it went in the book.</li>
</ul>

<footer class="doc">Written 1 December 2026. Temperatures are tuning starting points, not vendor specifications &#8212; the spool label wins.</footer>
</main>"""
    (SITE / "index.html").write_text(shell("3D Printing Course", "A four-book workshop course", inner, home=True))

SITE.mkdir(exist_ok=True)
(SITE / ".nojekyll").write_text("")   # Pages/Jekyll drops _underscore paths without this
total = 0
for i, (stem, title, blurb) in enumerate(BOOKS):
    n = build_book(i, stem, title, blurb)
    total += n
    print(f"  {stem+'.html':28} {n} sections")
build_index()

# Pages serves no directory listing, so scad/ needs a real page.
scad_dir = SITE / "scad"
if scad_dir.is_dir():
    rows = "".join(
        f'<li><a href="{f.name}"><b>{f.name}</b></a> <span class="meta">{f.stat().st_size:,} bytes</span></li>'
        for f in sorted(scad_dir.iterdir()) if f.is_file() and f.name != "index.html")
    (scad_dir / "index.html").write_text(shell(
        "OpenSCAD source — 3D Printing Course", "OpenSCAD source",
        f'''<main class="wrap" id="main"><h2 style="border-top:0;padding-top:0">Tested OpenSCAD files</h2>
<p class="lede">Every file here was rendered and exported to a manifold STL on a local OpenSCAD 2021.01 before it went into Book 4. They are not untested samples.</p>
<ul class="dlgrid">{rows}</ul>
<div class="box"><span class="tag">Libraries</span><p><code>tray-customizer.scad</code> needs BOSL2. Install the MakerWorld library set into <code>~/.local/share/OpenSCAD/libraries/</code>. Note the version caveat in Book 4.</p></div>
<div class="pager"><a href="../index.html">&#8592; <b>Course home</b></a><a href="../04-parametric-design.html"><b>Parametric Design</b> &#8594;</a></div></main>''',
        desc="Tested OpenSCAD source files from the parametric design book."))
    print("  scad/index.html              generated (fixes the 404)")
print(f"  index.html                   landing · {total} sections linked")

# Pages serves no directory listing, so scad/ needs a real page.
scad_dir = SITE / "scad"
if scad_dir.is_dir():
    rows = "".join(
        f'<li><a href="{f.name}"><b>{f.name}</b></a> <span class="meta">{f.stat().st_size:,} bytes</span></li>'
        for f in sorted(scad_dir.iterdir()) if f.is_file() and f.name != "index.html")
    (scad_dir / "index.html").write_text(shell(
        "OpenSCAD source — 3D Printing Course", "OpenSCAD source",
        f'''<main class="wrap" id="main"><h2 style="border-top:0;padding-top:0">Tested OpenSCAD files</h2>
<p class="lede">Every file here was rendered and exported to a manifold STL on a local OpenSCAD 2021.01 before it went into Book 4. They are not untested samples.</p>
<ul class="dlgrid">{rows}</ul>
<div class="box"><span class="tag">Libraries</span><p><code>tray-customizer.scad</code> needs BOSL2. Install the MakerWorld library set into <code>~/.local/share/OpenSCAD/libraries/</code>. Note the version caveat in Book 4.</p></div>
<div class="pager"><a href="../index.html">&#8592; <b>Course home</b></a><a href="../04-parametric-design.html"><b>Parametric Design</b> &#8594;</a></div></main>''',
        desc="Tested OpenSCAD source files from the parametric design book."))
    print("  scad/index.html              generated (fixes the 404)")
