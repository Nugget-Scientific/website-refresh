#!/usr/bin/env python3
"""Component gallery for GitHub Pages (components/index.html).

Every block of the new Nugget site, rendered with the real compiled theme CSS, in one long page.
Hotkey N overlays each block's name (the same names the copy brief uses), a second press labels
every copy slot; Esc hides. Block markup comes straight from theme_nugget/tools/gen_pages.py, the
block library + page compositions from content/tools/brief_v2.py, the CSS + icon fonts from the
local Odoo (http://localhost:8069, db nugget_web) so the gallery is pixel-identical to the theme.

Run from the website repo root:  python3 content/tools/gallery.py
"""
import html, json, pathlib, re, urllib.request

R = pathlib.Path(__file__).resolve().parents[2]
THEME = pathlib.Path("/Users/noahweaver/sites/odoo-playground/Nugget-ERP/theme_nugget")
ODOO = "http://localhost:8069"
OUT = R / "components"; ASSETS = OUT / "assets"
DOC = "https://docs.google.com/document/d/1oxPnB3YRNAUBLKDvo1ParXAgT0d-EGPWJP9lfZO0oU8/edit"
E = html.escape

# ---- load the theme's page generator without its emit side effects (it writes pages.xml on import)
gsrc = (THEME / "tools/gen_pages.py").read_text()
g = {"__file__": str(THEME / "tools/gen_pages.py"), "__name__": "gen_pages"}
exec(gsrc.split("# ---------------------------------------------------------------- emit")[0], g)
GP = {p[2]: p[3] for p in g["PAGES"]}                       # url -> [section html]
# ---- load the brief's block library + compositions (cut before its rendering code)
bsrc = (R / "content/tools/brief_v2.py").read_text()
b = {"__file__": str(R / "content/tools/brief_v2.py"), "__name__": "brief"}
exec(bsrc.split("def wix_body")[0], b)
B, BP, SB = b["B"], b["PAGES"], b["SB"]

def sec(url, i): return GP[url][i]
# an Image + copy with every optional slot switched on (bullets, stats and a button), built from the same kit functions
IMAGE_COPY_FULL = g["section"](g["split"](g["figure"]("4x3"), g["split_copy"](
    g["word"](0), g["ttl"](0) + " sit amet", g["para"](2), g["STD_BULLETS"],
    actions=g["btn"]("Request Service", "/request-hamilton-service", "secondary", arrow=True), st=g["STD_STATS"])), name="Image + copy")
SAMPLE = {
    "Hero": sec("/home", 0), "Trust strip": sec("/home", 1), "Section title + cards": sec("/home", 2), "Services panel": sec("/home", 3),
    "Image + copy": IMAGE_COPY_FULL,
    "Page header": sec("/hamiltonstarservices", 0), "Process steps": sec("/hamiltonstarservices", 2), "Pricing table": sec("/hamiltonstarservices", 3),
    "FAQ": sec("/hamiltonstarservices", 4), "Call to action": sec("/hamiltonstarservices", 5),
    "Service contract process chart": sec("/service-contracts", 2), "Pricing tiers": sec("/service-contracts", 3),
    "Lead form": sec("/request-hamilton-service", 1), "Values index": sec("/about-us", 2), "Metrics bar": sec("/about-us", 3),
    "Coverage grid": sec("/where-we-serve", 1), "Listing": sec("/careers", 2), "Testimonial": sec("/testimonials", 1),
    "Testimonial grid": sec("/testimonials", 2), "Team grid": sec("/team", 1), "Legal text": sec("/terms", 1),
}
missing = [k for k in B if k not in SAMPLE]
assert not missing, f"no sample for {missing}"

# ---- slot labels: block -> [[selector, label] | [groupSelector, {subSelector: label}]]; "{n}" = 1-based index;
#      a label starting with "fixed" marks words that are not copy slots (sitemap names, phone, the PDF chart).
ST = [[".ns-sectitle .ns-eyebrow", "Eyebrow"], [".ns-sectitle h2", "Heading"]]
STL = ST + [[".ns-sectitle > div > p", "Lede"]]
SLOTS = {
    "Hero": [[".ns-eyebrow", "Eyebrow"], [".ns-hero-title", "Headline"], [".ns-hero-lede", "Lede"], [".ns-hero-proof > li", "Proof {n}"],
             ["figcaption", "Photo caption"], [".ns-hero-actions .ns-btn--primary", "fixed · sitemap name"], [".ns-hero-actions .ns-btn--secondary", "fixed · phone"]],
    "Page header": [[".ns-crumbs", "fixed · breadcrumb"], ["h1", "fixed · page title (sitemap)"], [".ns-pagehead > .ns-wrap > p", "Lede"]],
    "Trust strip": [[".ns-logobar-label", "Label"], [".ns-logobar ul", "Brand names"]],
    "Section title + cards": STL + [[".ns-sectitle-aside", "fixed · sitemap link"],
        [".ns-card", {"h3": "Card {n} title", ".ns-card-tags": "Card {n} tags", ".ns-card-body > p": "Card {n} sentence", "figcaption": "Card {n} photo caption", ".ns-card-foot": "fixed · sitemap name"}]],
    "Services panel": [[".ns-split-copy .ns-eyebrow", "Eyebrow"], [".ns-split-copy h2", "Heading"], [".ns-split-copy > p", "Paragraph"], [".ns-numlist", "fixed · services index (sitemap)"]],
    "Image + copy": [[".ns-split-copy .ns-eyebrow", "Eyebrow"], [".ns-split-copy h2", "Heading"], [".ns-split-copy > p", "Paragraph"], [".ns-bullets > li", "Bullet {n}"],
                     [".ns-stat", "Stat {n}"], [".ns-btn-row .ns-btn", "Button"], ["figcaption", "Photo caption"]],
    "Process steps": ST + [[".ns-step", {"h3": "Step {n} title", "p": "Step {n} sentence", ".ns-step-meta": "Step {n} time"}]],
    "Pricing table": STL + [["caption", "Table caption"], ["thead tr", "Column headers"], ["tbody tr", "Row {n}"], [".ns-note", "Note"]],
    "Pricing tiers": STL + [[".ns-tier", {".ns-tier-name": "Tier {n} name", ".ns-tier-price": "Tier {n} price · period", "p": "Tier {n} sentence", "ul": "Tier {n} includes", ".ns-btn": "fixed · sitemap name"}], [".ns-note", "Note"]],
    "FAQ": ST + [["details", {"summary": "Q{n}", ".ns-faq-a": "A{n}"}]],
    "Metrics bar": [[".ns-metric", "Metric {n}"]],
    "Values index": ST + [[".ns-numlist > li", "Item {n}"]],
    "Testimonial": [["blockquote", "Quote"], [".ns-quote-name", "Name"], [".ns-quote-role", "Role"]],
    "Testimonial grid": ST + [[".ns-quotegrid > .ns-quote", "Quote {n}"]],
    "Team grid": STL + [[".ns-person", "Person {n}"]],
    "Listing": STL + [[".ns-sectitle-aside", "fixed · sitemap link"], [".ns-listing > li", "Row {n}"], [".ns-note", "Note"]],
    "Coverage grid": STL + [[".ns-region", "Region {n}"], [".ns-note", "Note"]],
    "Lead form": [[".ns-leadform-head .ns-eyebrow", "Form eyebrow"], [".ns-leadform-head h3", "Form title"], [".ns-leadform-head p", "Form lede"],
                  [".ns-leadform-grid", "Field labels"], [".ns-leadform-foot button", "Submit button"], [".ns-leadform-foot p", "Promise line"],
                  [".ns-split-copy .ns-eyebrow", "Side eyebrow"], [".ns-split-copy h2", "Side heading"], [".ns-split-copy > p", "Side paragraph"], [".ns-split-copy .ns-bullets > li", "Side bullet {n}"]],
    "Legal text": [[".ns-prose", "Body"], [".ns-prose-meta", "Effective date"]],
    "Service contract process chart": [[".ns-sectitle .ns-eyebrow", "Eyebrow"], [".ns-sectitle h2", "fixed · chart title"], [".ns-flow", "fixed · from your PDF"]],
    "Call to action": [[".ns-cta h2", "Heading"], [".ns-cta-inner p", "Sub-line"], [".ns-cta-actions .ns-btn", "Button"], [".ns-cta-phone", "fixed · phone"]],
}

# ---- mirror the compiled theme CSS + the icon fonts it needs
def get(path): return urllib.request.urlopen(ODOO + path, timeout=30).read()
page = get("/hamiltonstarservices").decode()
css_url = re.search(r'href="(/web/assets/[^"]*web\.assets_frontend\.min\.css)"', page).group(1)
css = get(css_url).decode()
(ASSETS / "fonts").mkdir(parents=True, exist_ok=True); (ASSETS / "img").mkdir(exist_ok=True)
def mirror(pattern, src_fmt):
    def sub(m):
        name = m.group(1); dest = ASSETS / "fonts" / name
        if not dest.exists(): dest.write_bytes(get(src_fmt.format(name)))
        return f"fonts/{name}"
    return re.sub(pattern, sub, css)
css = mirror(r"/web/static/src/libs/fontawesome/css/\.\./fonts/(fontawesome-webfont\.\w+)\?v=4\.7\.0", "/web/static/src/libs/fontawesome/fonts/{}")
css = mirror(r"/web/static/lib/odoo_ui_icons/fonts/(odoo_ui_icons\.\w+)", "/web/static/lib/odoo_ui_icons/fonts/{}")
(ASSETS / "frontend.css").write_text(css)
for img in ["gear-cyan.png", "logo-white.png"]:
    (ASSETS / "img" / img).write_bytes((THEME / "static/src/img" / img).read_bytes())

# ---- page
def used_on(block):
    return [name for name, url, slug, comp in BP if block in comp]
def fix(h):
    h = h.replace("/theme_nugget/static/src/img/", "assets/img/")
    h = re.sub(r'href="(/[^"]*)"', lambda m: f'href="{SB}{m.group(1)}" target="_blank" rel="noopener"', h)   # site links open the sandbox page
    return h
blocks, index = [], []
for i, name in enumerate(B, 1):
    purpose, path, slots = B[name]
    pages = used_on(name); bid = "b-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    short = ", ".join(pages[:3]) + (f" +{len(pages)-3} more" if len(pages) > 3 else "")
    blocks.append(f'<div class="g-block" id="{bid}" data-block="{E(name)}" data-slots="{E("; ".join(l for l, _ in slots) or "no copy slots")}">'
                  f'<button class="g-badge" type="button" title="{E(purpose)}&#10;&#10;Used on: {E(", ".join(pages))}&#10;Click to copy the block name">'
                  f'<b>{E(name)}</b><small>{i:02d} · used on {len(pages)} page{"s" if len(pages) != 1 else ""} · {E(short)}</small></button>{fix(SAMPLE[name])}</div>')
    index.append(f'<a href="#{bid}"><span>{i:02d}&nbsp; {E(name)}</span><small>{len(pages)} pg</small></a>')

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nugget website — component gallery</title>
<link rel="icon" href="../assets/logo-color.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&amp;display=swap">
<link rel="stylesheet" href="assets/frontend.css">
<style>
/* gallery chrome — everything prefixed g-, the blocks below use the untouched theme CSS */
.g-bar{{position:fixed;top:0;left:0;right:0;height:52px;z-index:10000;background:#11141a;color:#fff;display:flex;align-items:center;gap:16px;padding:0 20px;font:500 12px/1 'IBM Plex Mono',monospace;letter-spacing:.03em;box-shadow:0 1px 0 rgba(255,255,255,.08)}}
.g-bar img{{height:22px;width:auto;display:block}}
.g-bar .g-title{{font:700 14px/1 Archivo,sans-serif;letter-spacing:-.01em;white-space:nowrap}}
.g-bar .g-title small{{font:500 11px/1 'IBM Plex Mono',monospace;color:rgba(255,255,255,.55);margin-left:10px}}
.g-hintline{{flex:1;text-align:center;color:rgba(255,255,255,.62)}}
.g-bar kbd,.g-toast kbd{{display:inline-block;border:1px solid rgba(255,255,255,.4);border-radius:4px;padding:3px 6px 2px;font:600 11px/1 'IBM Plex Mono',monospace;color:#fff;background:rgba(255,255,255,.08);margin:0 2px}}
.g-btn{{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.3);border-radius:5px;padding:9px 12px;font:600 12px/1 'IBM Plex Mono',monospace;cursor:pointer;text-decoration:none;white-space:nowrap}}
.g-btn:hover{{border-color:#fff}} .g-btn.g-primary{{background:#1697C9;border-color:#1697C9}} .g-btn.g-primary:hover{{background:#127fa9}}
.g-index{{position:fixed;top:60px;right:20px;z-index:10000;background:#fff;color:#11141a;border-radius:10px;box-shadow:0 14px 44px rgba(0,0,0,.28);padding:10px;width:340px;max-height:calc(100vh - 80px);overflow:auto;display:none}}
.g-index.open{{display:block}}
.g-index a{{display:flex;justify-content:space-between;gap:12px;padding:8px 10px;border-radius:6px;color:#11141a;text-decoration:none;font:500 13px/1.3 Archivo,sans-serif}}
.g-index a:hover{{background:#EEF6FA;color:#0C6182}} .g-index a small{{color:#6b7280;font:500 11px 'IBM Plex Mono',monospace}}
.g-index p{{margin:4px 10px 10px;font:400 12px/1.5 Archivo,sans-serif;color:#565c64}}
#wrapwrap{{padding-top:52px}}
.g-block{{position:relative;scroll-margin-top:72px}}
body.g-on .g-block{{outline:2px dashed rgba(22,151,201,.6);outline-offset:-2px;padding-top:46px;background:#F4F4F1}}
.g-badge{{position:absolute;top:6px;left:12px;z-index:9000;display:none;flex-direction:column;align-items:flex-start;gap:3px;background:#11141a;color:#fff;border:0;border-radius:6px;padding:8px 11px;text-align:left;cursor:pointer;box-shadow:0 8px 24px rgba(0,0,0,.28)}}
.g-badge b{{font:700 14px/1.1 Archivo,sans-serif;letter-spacing:-.01em}} .g-badge small{{font:500 10px/1.3 'IBM Plex Mono',monospace;color:rgba(255,255,255,.62);letter-spacing:.04em}}
body.g-on .g-badge{{display:flex}} .g-badge:hover{{background:#1f2430}} .g-badge.copied{{background:#1697C9}} .g-badge.copied small{{color:#fff}}
body.g-slots [data-g-slot]{{outline:1px dashed rgba(22,151,201,.85);outline-offset:3px}}
body.g-slots [data-g-fixed]{{outline:1px dotted rgba(0,0,0,.4);outline-offset:3px}}
.g-tags{{position:absolute;top:0;left:0;width:100%;height:0;z-index:8999;pointer-events:none}}
.g-tag{{position:absolute;background:#1697C9;color:#fff;font:600 10px/1 'IBM Plex Mono',monospace;letter-spacing:.06em;text-transform:uppercase;padding:4px 6px 3px;border-radius:3px 3px 3px 0;white-space:nowrap;box-shadow:0 2px 6px rgba(0,0,0,.18)}}
.g-tag.fixed{{background:#6b7280}}
.g-toast{{position:fixed;bottom:22px;left:50%;transform:translate(-50%,20px);z-index:10001;background:rgba(17,20,26,.94);color:#fff;border-radius:999px;padding:11px 18px;font:500 12px/1 'IBM Plex Mono',monospace;box-shadow:0 10px 30px rgba(0,0,0,.3);opacity:0;transition:.25s;pointer-events:none}}
.g-toast.show{{opacity:1;transform:translate(-50%,0)}}
@media (max-width:1100px){{.g-hintline{{display:none}}}}
@media (max-width:760px){{.g-bar .g-title small,.g-doc{{display:none}}}}
@media (max-width:560px){{.g-bar{{gap:10px;padding:0 12px}} #g-index-btn{{display:none}} .g-index{{right:10px;left:10px;width:auto}} .g-bar img{{height:18px}}}}
</style>
</head>
<body>
<div class="g-bar">
  <img src="assets/img/logo-white.png" alt="Nugget Scientific">
  <div class="g-title">Component gallery<small>{len(B)} blocks · the names used in the copy brief</small></div>
  <div class="g-hintline">Press <kbd>N</kbd> for block names · <kbd>N</kbd> again for copy slots · <kbd>Esc</kbd> hides · <kbd>I</kbd> index · click a name to copy it</div>
  <button class="g-btn g-primary" id="g-labels" type="button">Labels: off</button>
  <button class="g-btn" id="g-index-btn" type="button">Index</button>
  <a class="g-btn g-doc" href="{DOC}" target="_blank" rel="noopener">Copy doc ↗</a>
</div>
<div class="g-index" id="g-index">
  <p>Jump to a block. Type the same name into a page’s composition list in the copy doc.</p>
  {"".join(index)}
</div>
<div id="wrapwrap"><main><div id="wrap" class="oe_structure">
{chr(10).join(blocks)}
</div></main></div>
<div class="g-tags" id="g-tags"></div>
<div class="g-toast" id="g-toast"></div>
<script>
const SLOTS = {json.dumps(SLOTS, ensure_ascii=False)};
const body = document.body, tags = document.getElementById('g-tags'), toastEl = document.getElementById('g-toast'), idx = document.getElementById('g-index');
let mode = 0, toastT;
function toast(msg){{ toastEl.innerHTML = msg; toastEl.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove('show'), 1800); }}
function clearSlots(){{ document.querySelectorAll('[data-g-slot],[data-g-fixed]').forEach(el => {{ el.removeAttribute('data-g-slot'); el.removeAttribute('data-g-fixed'); }}); tags.innerHTML = ''; }}
function mark(el, label){{ el.setAttribute(label.startsWith('fixed') ? 'data-g-fixed' : 'data-g-slot', label); }}
function applySlots(){{
  clearSlots();
  document.querySelectorAll('.g-block').forEach(block => {{
    for (const [sel, spec] of (SLOTS[block.dataset.block] || [])) {{
      block.querySelectorAll(sel).forEach((node, i) => {{
        const n = String(i + 1);
        if (typeof spec === 'string') mark(node, spec.replace('{{n}}', n));
        else for (const [sub, lab] of Object.entries(spec)) {{ const el = node.querySelector(sub); if (el) mark(el, lab.replace('{{n}}', n)); }}
      }});
    }}
  }});
  layoutTags();
}}
function layoutTags(){{
  tags.innerHTML = '';
  const placed = [];                                   // [l, t, r, b] of tags already drawn, page coords
  const hit = (a) => placed.some(p => a[0] < p[2] + 5 && a[2] + 5 > p[0] && a[1] < p[3] + 3 && a[3] + 3 > p[1]);
  const marks = [...document.querySelectorAll('[data-g-slot],[data-g-fixed]')];
  const boxes = marks.map(el => el.getBoundingClientRect());
  const pageW = document.documentElement.clientWidth;
  marks.forEach((el, i) => {{
    const r = boxes[i]; if (!r.width && !r.height) return;
    const fixed = el.hasAttribute('data-g-fixed');
    const t = document.createElement('span');
    t.className = 'g-tag' + (fixed ? ' fixed' : ''); t.textContent = el.getAttribute(fixed ? 'data-g-fixed' : 'data-g-slot');
    tags.appendChild(t);
    const w = t.offsetWidth, h = t.offsetHeight, sx = window.scrollX, sy = window.scrollY;
    // preferred: in the gutter to the right of the element, so the tag never covers the line above
    // the gutter is only usable if no other labelled element sits there
    const free = (c) => !boxes.some((o, j) => j !== i && o.width && c[0] < o.right + sx && c[0] + w > o.left + sx && c[1] < o.bottom + sy && c[1] + h > o.top + sy);
    const cands = [];
    if (r.right + 8 + w < pageW - 8) for (let k = 0; k < 6; k++) {{
      const c = [r.right + 8 + sx, r.top + sy + 1 + k * (h + 3)];
      if (free(c)) cands.push(c);
    }}
    // fallback: above the element, sliding right then up
    for (let k = 0; k < 8; k++) cands.push([r.left + sx + k * (w + 6), r.top + sy - 5 - h]);
    for (let k = 1; k < 4; k++) cands.push([r.left + sx, r.top + sy - 5 - h - k * (h + 3)]);
    let pick = cands[0] || [r.left + sx, r.top + sy - 5 - h];
    for (const c of cands) {{ if (!hit([c[0], c[1], c[0] + w, c[1] + h])) {{ pick = c; break; }} }}
    placed.push([pick[0], pick[1], pick[0] + w, pick[1] + h]);
    t.style.left = pick[0] + 'px'; t.style.top = pick[1] + 'px';
  }});
}}
function setMode(m, quiet){{
  mode = m; body.classList.toggle('g-on', m > 0); body.classList.toggle('g-slots', m === 2);
  if (m === 2) applySlots(); else clearSlots();
  document.getElementById('g-labels').textContent = ['Labels: off', 'Labels: names', 'Labels: names + slots'][m];
  history.replaceState(null, '', m ? '?labels=' + m : location.pathname);
  if (!quiet) toast(['Labels off', 'Block names on — <kbd>N</kbd> again for copy slots', 'Block names + copy slots — <kbd>Esc</kbd> hides'][m]);
}}
document.getElementById('g-labels').onclick = () => setMode((mode + 1) % 3);
document.getElementById('g-index-btn').onclick = () => idx.classList.toggle('open');
idx.addEventListener('click', e => {{ if (e.target.closest('a')) {{ idx.classList.remove('open'); if (!mode) setMode(1, true); }} }});
document.addEventListener('keydown', e => {{
  if (e.target.matches('input,textarea,select') || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === 'n' || e.key === 'N') setMode((mode + 1) % 3);
  else if (e.key === 'Escape') {{ setMode(0); idx.classList.remove('open'); }}
  else if (e.key === 'i' || e.key === 'I') idx.classList.toggle('open');
}});
document.querySelectorAll('.g-badge').forEach(btn => btn.addEventListener('click', e => {{
  e.preventDefault(); const name = btn.closest('.g-block').dataset.block;
  const done = () => {{ btn.classList.add('copied'); toast('Copied “' + name + '” — paste it into a composition list'); setTimeout(() => btn.classList.remove('copied'), 1200); }};
  (navigator.clipboard ? navigator.clipboard.writeText(name) : Promise.reject()).then(done, () => {{ window.prompt('Block name', name); }});
}}));
document.querySelectorAll('#wrap form').forEach(f => f.addEventListener('submit', e => e.preventDefault()));
let rt; window.addEventListener('resize', () => {{ clearTimeout(rt); rt = setTimeout(() => mode === 2 && layoutTags(), 120); }});
document.addEventListener('toggle', () => mode === 2 && layoutTags(), true);
window.addEventListener('load', () => mode === 2 && layoutTags());
if (document.fonts) document.fonts.ready.then(() => mode === 2 && layoutTags());
const want = parseInt(new URLSearchParams(location.search).get('labels') || '0', 10);
if (want) setMode(Math.min(want, 2), true);
</script>
</body>
</html>
'''
OUT.mkdir(exist_ok=True)
(OUT / "index.html").write_text(HTML)
print(f"wrote components/index.html ({len(HTML)//1024} KB), {len(B)} blocks; css {len(css)//1024} KB from {css_url}")
