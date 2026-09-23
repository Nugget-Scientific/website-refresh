#!/usr/bin/env python3
"""Page-composition copy brief (v3 doc): per page, the blocks in order with keep/remove/replace, the copy slots
under each block, the page's existing Wix text, and a block library at the back. Output: single-line HTML for
upload as a Google Doc. Labels are stable ("Eyebrow:", "Headline:") because Claude parses them back."""
import html, pathlib, re, csv
W = pathlib.Path(__file__).resolve().parents[2]
SB = "https://nugget-erp-sandbox-38393760.dev.odoo.com"
E = html.escape

# ---- block library: name -> (purpose, where to see it, slots [(label, guide)])
B = {
 "Hero": ("The opener of the home page only: big headline, one lede, two buttons, a proof line, one photo.", "/", [
   ("Eyebrow", "2–3 words"), ("Headline", "6–9 words, one sentence, a period"), ("Lede", "1–2 sentences, ≤ 35 words"),
   ("Proof 1", "value + label, e.g. 19 yrs experience"), ("Proof 2", ""), ("Proof 3", ""), ("Photo caption", "what the photo shows")]),
 "Page header": ("Every inner page starts with one: breadcrumb, the page title from the sitemap, one lede sentence.", "/hamiltonstarservices", [("Lede", "one sentence, ≤ 25 words")]),
 "Trust strip": ("A thin strip of the instrument brands we service, set in type.", "/", [("Label", "2 words"), ("Brand names", "4–6, comma-separated, written as their owners write them")]),
 "Section title + cards": ("A heading with a right-hand link, then 3–4 cards with a photo, title, tags, one sentence and a link.", "/", [
   ("Eyebrow", "2–3 words"), ("Heading", "3–7 words, a claim"), ("Lede", "optional, one sentence"),
   ("Card 1 title", "2–5 words"), ("Card 1 tags", "2–3 service types, comma-separated"), ("Card 1 sentence", "≤ 25 words"), ("Card 1 photo caption", ""),
   ("Card 2 title", ""), ("Card 2 tags", ""), ("Card 2 sentence", ""), ("Card 2 photo caption", ""),
   ("Card 3 title", ""), ("Card 3 tags", ""), ("Card 3 sentence", ""), ("Card 3 photo caption", ""),
   ("Card 4 title", ""), ("Card 4 tags", ""), ("Card 4 sentence", ""), ("Card 4 photo caption", "")]),
 "Services panel": ("White panel: intro copy on the left, the numbered index of the service pages on the right (names come from the sitemap).", "/", [
   ("Eyebrow", "2–3 words"), ("Heading", "3–9 words"), ("Paragraph", "1–2 sentences, ≤ 40 words")]),
 "Image + copy": ("A photo beside a heading, a paragraph, three benefit bullets, optionally three stats or a button. Alternates sides down a page.", "/hamiltonstarservices", [
   ("Eyebrow", "2–3 words"), ("Heading", "3–7 words"), ("Paragraph", "1–3 sentences, ≤ 45 words"),
   ("Bullet 1", "bold 2–3 word lead, then one sentence"), ("Bullet 2", ""), ("Bullet 3", ""),
   ("Stat 1", "optional: value + label"), ("Stat 2", ""), ("Stat 3", ""), ("Button", "optional: a sitemap page name"), ("Photo caption", "")]),
 "Process steps": ("Three or four steps in a row: Step 01 label, title, one sentence, optional time promise.", "/hamiltonstarservices", [
   ("Eyebrow", ""), ("Heading", "3–7 words"), ("Step 1 title", "what the customer does or gets"), ("Step 1 sentence", ""), ("Step 1 time", "optional, e.g. Within 24 hours"),
   ("Step 2 title", ""), ("Step 2 sentence", ""), ("Step 2 time", ""), ("Step 3 title", ""), ("Step 3 sentence", ""), ("Step 3 time", ""), ("Step 4 title", "optional"), ("Step 4 sentence", ""), ("Step 4 time", "")]),
 "Pricing table": ("A clean table with a mono caption: service / part number / price rows, and a note under it.", "/hamiltonstarservices", [
   ("Eyebrow", ""), ("Heading", ""), ("Lede", "optional"), ("Table caption", "instrument + pricing basis"), ("Column headers", "3, comma-separated"),
   ("Row 1", "service | part no. | price, e.g. Preventative maintenance | Service13 | $3,200.00"), ("Row 2", ""), ("Row 3", ""), ("Row 4", ""), ("Note", "one sentence, e.g. what pricing excludes")]),
 "Pricing tiers": ("Three side-by-side tiers with an included / not-included list and a button; the middle one is featured.", "/service-contracts", [
   ("Eyebrow", ""), ("Heading", ""), ("Lede", "optional"),
   ("Tier 1 name", ""), ("Tier 1 price", "full precision, e.g. $8,400.00"), ("Tier 1 period", "e.g. per year"), ("Tier 1 sentence", ""), ("Tier 1 includes", "up to 5 lines; prefix a line with NOT for not included"),
   ("Tier 2 name", "featured"), ("Tier 2 price", ""), ("Tier 2 period", ""), ("Tier 2 sentence", ""), ("Tier 2 includes", ""),
   ("Tier 3 name", ""), ("Tier 3 price", ""), ("Tier 3 period", ""), ("Tier 3 sentence", ""), ("Tier 3 includes", ""), ("Note", "")]),
 "FAQ": ("An accordion of 4–8 questions; the first opens by default.", "/hamiltonstarservices", [
   ("Eyebrow", ""), ("Heading", ""), ("Q1", "as a customer asks it"), ("A1", "2–3 sentences"), ("Q2", ""), ("A2", ""), ("Q3", ""), ("A3", ""), ("Q4", ""), ("A4", "")]),
 "Metrics bar": ("Four big figures in a light strip (300+, ~170, 18, 19 yrs).", "/about-us", [("Metric 1", "value + label"), ("Metric 2", ""), ("Metric 3", ""), ("Metric 4", "")]),
 "Values index": ("A three-column numbered list of short titles with one-liners (used for values, reasons to buy).", "/about-us", [
   ("Eyebrow", ""), ("Heading", ""), ("Item 1", "title — one sentence"), ("Item 2", ""), ("Item 3", ""), ("Item 4", "optional"), ("Item 5", "optional"), ("Item 6", "optional")]),
 "Testimonial": ("One large quote with name and role.", "/testimonials", [("Eyebrow", ""), ("Heading", ""), ("Quote", "1–3 sentences, verbatim, with permission"), ("Name", ""), ("Role", "role · organization type")]),
 "Testimonial grid": ("Up to six quotes in cards.", "/testimonials", [("Eyebrow", ""), ("Heading", ""), ("Quote 1", "quote | name | role"), ("Quote 2", ""), ("Quote 3", ""), ("Quote 4", ""), ("Quote 5", ""), ("Quote 6", "")]),
 "Team grid": ("Portraits with name, role and a sentence.", "/team", [("Eyebrow", ""), ("Heading", ""), ("Lede", ""), ("Person 1", "name | role | one-sentence bio"), ("Person 2", ""), ("Person 3", ""), ("Person 4", ""), ("Person 5", ""), ("Person 6", "")]),
 "Listing": ("Rows for careers or inventory: title, a mono meta line, one sentence, a small button.", "/careers", [
   ("Eyebrow", ""), ("Heading", ""), ("Lede", "optional"), ("Row 1", "title | meta (e.g. Houston, TX · Full-time) | sentence | button label"), ("Row 2", ""), ("Row 3", ""), ("Row 4", "optional"), ("Row 5", "optional"), ("Note", "optional")]),
 "Coverage grid": ("Regions as columns with states and a service level beside each.", "/where-we-serve", [
   ("Eyebrow", ""), ("Heading", ""), ("Lede", ""), ("Region 1", "name: State (level), State (level), … — mark HQ with *"), ("Region 2", ""), ("Region 3", ""), ("Note", "")]),
 "Lead form": ("The form card with a promise line, beside a short 'what happens next' copy block.", "/request-hamilton-service", [
   ("Form eyebrow", ""), ("Form title", "2–5 words"), ("Form lede", "one sentence"), ("Field labels", "up to 7, comma-separated, in order"), ("Submit button", "a sitemap page name, e.g. Request Service"), ("Promise line", "e.g. An engineer replies within one business day"),
   ("Side eyebrow", ""), ("Side heading", ""), ("Side paragraph", ""), ("Side bullet 1", ""), ("Side bullet 2", ""), ("Side bullet 3", "")]),
 "Legal text": ("Long-form copy with headings and lists (Terms, Do Not Sell).", "/terms", [("Effective date", ""), ("Body", "paste the full text with headings; keep headings on their own lines")]),
 "Service contract process chart": ("Your flowchart, redrawn. Fixed wording from the PDF; changes go through Claude.", "/service-contracts", []),
 "Call to action": ("The dark closing band on every page: one claim, one sub-line, one button, the phone.", "/", [("Heading", "3–7 words, a claim"), ("Sub-line", "one sentence"), ("Button", "a sitemap page name")]),
}

# ---- pages: (name, url, wix slug, [block names in order])
SERVICE = ["Page header", "Image + copy", "Process steps", "Pricing table", "FAQ", "Call to action"]
PAGES = [
 ("Home", "/", "home", ["Hero", "Trust strip", "Section title + cards", "Services panel", "Image + copy", "Call to action"]),
 ("Hamilton STAR Services", "/hamiltonstarservices", "hamiltonstarservices", SERVICE),
 ("Technical Services", "/technical-services", "technical-services", SERVICE),
 ("Field Verification Service", "/field-verification-service", "field-verification-service", SERVICE),
 ("Method Development", "/method-development", "method-development", SERVICE),
 ("KingFisher Flex 96 Services", "/thermo-kingfisher-flex-96-service", "thermo-kingfisher-flex-96-service", SERVICE),
 ("QuantStudio Services", "/thermo-quantstudio-service", None, SERVICE),
 ("Tecan Evo Services", "/tecan-evo-service", None, SERVICE),
 ("Service Contracts", "/service-contracts", None, ["Page header", "Image + copy", "Service contract process chart", "Pricing tiers", "FAQ", "Call to action"]),
 ("Request Service", "/request-hamilton-service", "request-hamilton-service", ["Page header", "Lead form", "Process steps", "Call to action"]),
 ("Sell Us Equipment", "/sell-us-equipment", None, ["Page header", "Lead form", "Process steps", "Call to action"]),
 ("Contact Us", "/contact", "contact", ["Page header", "Lead form", "Process steps", "Call to action"]),
 ("About Us", "/about-us", "about-us", ["Page header", "Image + copy", "Values index", "Metrics bar", "Image + copy", "Call to action"]),
 ("Where We Serve", "/where-we-serve", "where-we-serve", ["Page header", "Coverage grid", "Image + copy", "Call to action"]),
 ("Inventory", "/inventory", "inventory", ["Page header", "Section title + cards", "Values index", "Call to action"]),
 ("Hamilton Microlab STAR", "/hamilton-microlab-star", "hamilton-microlab-star", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("Thermo KingFisher Flex", "/thermofisherkingfisherflex", "thermofisherkingfisherflex", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("Hamilton Accessories", "/on-deck-accessories", "on-deck-accessories", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("Laboratory Accessories", "/laboratory-accessories", "laboratory-accessories", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("System Components", "/system-components", "system-components", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("Testimonials", "/testimonials", None, ["Page header", "Testimonial", "Testimonial grid", "Call to action"]),
 ("Team", "/team", None, ["Page header", "Team grid", "Image + copy", "Call to action"]),
 ("Careers", "/careers", "careers", ["Page header", "Image + copy", "Listing", "Call to action"]),
 ("Terms & Policies", "/terms", "terms", ["Page header", "Legal text"]),
 ("Do Not Sell My Information", "/do-not-sell-my-information", "do-not-sell-my-information", ["Page header", "Legal text"]),
]

def wix_body(slug):
    if not slug: return []
    p = W / 'content' / 'wix-export' / 'pages' / f'{slug}.md'
    if not p.exists(): return []
    t = p.read_text(); t = t.split('\n---', 2)[-1] if t.startswith('---') else t
    t = re.split(r'\n## (Images|Outbound links|Forms)', t)[0]
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t); t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', t)
    out, seen = [], set()
    for x in re.split(r'\n\s*\n', t):
        x = re.sub(r'^#+\s*', '', x).strip(' *')
        if len(x) > 1 and not x.startswith('<!--') and x not in seen and not re.match(r'^(Home|Services|Inventory|About|Where We Serve|Request Service|Careers|Contact Us|Info@|\(713\)|©)$', x):
            seen.add(x); out.append(x)
    return out

DEFERRED = {'/thermo-quantstudio-service', '/tecan-evo-service', '/sell-us-equipment', '/testimonials', '/team', '/hamilton-microlab-star', '/thermofisherkingfisherflex', '/on-deck-accessories', '/laboratory-accessories', '/system-components'}
GREY = 'style="background:#f3f3f3;border-left:4px solid #1697C9;padding:6px 12px"'
o = ['<h1>Nugget website — page composition &amp; copy brief (v3)</h1>',
     '<p><i>This document decides two things per page: which blocks the page is made of, in what order, and the words inside each block. Claude reads it and builds the pages exactly as written. Nothing here was written by Claude except the slot labels and length guides.</i></p>',
     '<h2>How to use it</h2><ol>'
     '<li><b>Composition.</b> Each page starts with a numbered list of blocks. Delete a line to drop a block, reorder lines to reorder blocks, or type a different block name from the <b>Block library</b> at the end to swap one in. Keep the numbering loose; the order of lines is what counts.</li>'
     '<li><b>Copy.</b> Under each block are its slots as <b>Label:</b> lines. Type after the colon. Leave a slot blank to keep it out. Where a block appears twice on a page (two “Image + copy” sections), each has its own set.</li>'
     '<li><b>Fixed words.</b> Page titles, button labels and the services index come from the sitemap sheet; the contract process chart comes from your PDF. They are not repeated here.</li>'
     '<li><b>Wix copy.</b> Where the current site has text for a page it sits in a grey box under the composition, to reuse or cut up.</li>'
     f'<li><b>See any block live</b> on the sandbox: each library entry links to a page that shows it (build {E(SB)}).</li></ol>']
for name, url, slug, blocks in PAGES:
    o.append(f'<h2>{E(name)} <span style="color:#666;font-size:80%">{E(url)}</span></h2>')
    o.append('<p><b>Composition</b> (edit this list to change the page):</p><ol>' + ''.join(f'<li>{E(b)}</li>' for b in blocks) + '</ol>')
    wb = [] if url in DEFERRED else wix_body(slug)
    if wb: o.append(f'<p><b>Your current Wix copy for this page</b> — reuse, cut up, or ignore:</p><div {GREY}>' + ''.join(f'<p>{E(x)}</p>' for x in wb) + '</div>')
    else: o.append('<p><i>New page — no Wix copy exists.</i></p>')
    if url in DEFERRED:
        o.append('<p><i>Deferred past October 1 in the V1 page decision. Composition is set above; copy slots get added when this page is scheduled.</i></p>'); continue
    for i, b in enumerate(blocks, 1):
        purpose, where, slots = B[b]
        o.append(f'<h3>{i} · {E(b)}</h3>')
        if not slots: o.append('<p><i>Fixed content; no slots.</i></p>'); continue
        o.append('<p>' + '<br/>'.join(f'<b>{E(l)}:</b> ' for l, g in slots) + '</p>')
o.append('<h2>Block library</h2><p><i>Every block a page can use. To add one to a page, type its name into that page’s composition list and copy its slot lines under the page.</i></p>')
for b, (purpose, where, slots) in B.items():
    o.append(f'<h3>{E(b)}</h3><p>{E(purpose)} <a href="{E(SB + where)}">See it on the sandbox: {E(where)}</a></p>')
    if slots: o.append('<p style="color:#555"><b>Slots:</b> ' + '; '.join(E(l) + (f' <span style="color:#888">({E(g)})</span>' if g else '') for l, g in slots) + '</p>')
o.append('<h2>Shared: footer</h2><p><b>Footer blurb:</b> (one sentence, the boilerplate)<br/><b>Column heading 1:</b> (Contact)<br/><b>Column heading 2:</b> (Quick links)<br/><b>Column heading 3:</b> (Hours)</p>')
doc = ''.join(o)
pathlib.Path(W / 'content' / 'copy-brief-v3.html').write_text(doc)
print(len(doc), 'bytes;', len(PAGES), 'pages;', len(B), 'blocks')
