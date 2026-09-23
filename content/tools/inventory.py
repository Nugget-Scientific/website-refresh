#!/usr/bin/env python3
"""Build the copy-slot inventory, the photo shot list and the V1 page-decision table
from the theme's generated pages (single source of truth) plus the Wix crawl.

Writes content/copy-slots.csv, content/shot-list.csv, content/v1-page-decision.csv.
No copy is written here: it lists what a human must write, where, and how long.
"""
import csv, re, pathlib, xml.etree.ElementTree as ET

W = pathlib.Path(__file__).resolve().parents[2]
THEME = pathlib.Path('/Users/noahweaver/sites/odoo-playground/Nugget-ERP/theme_nugget')
PAGES = ET.parse(THEME / 'data' / 'pages.xml').getroot()
FOOTER = (THEME / 'views' / 'footer.xml').read_text()
LOREM = re.compile(r'\b(lorem|ipsum|dolor|amet|consectetur|elit|tempor|magna|sed do|00\b|000)', re.I)

# slot type by element/class -> (label, guidance)
def slot_type(el, cls):
    t = el.tag
    if 'ns-eyebrow' in cls:        return 'Eyebrow', '2–3 words, sentence case (renders uppercase)'
    if 'ns-hero-title' in cls:     return 'Hero headline', '6–9 words, one sentence, a period'
    if 'ns-hero-lede' in cls:      return 'Hero lede', '1–2 sentences, ≤ 35 words'
    if 'ns-hero-proof' in cls:     return 'Proof line item', 'value + label, e.g. "19 yrs experience"'
    if 'ns-logobar-label' in cls:  return 'Strip label', '2 words'
    if 'ns-logobar' in cls and t == 'li': return 'Brand name', 'as its owner writes it, with ® / ™'
    if 'ns-card-tags' in cls:      return 'Card tag', 'a service type, 1–2 words'
    if 'ns-numlist--home' in cls:  return None, None
    if 'ns-numlist-d' in cls:      return 'Service one-liner', '≤ 8 words'
    if 'ns-card-kicker' in cls:    return 'Card kicker', '1–3 words'
    if 'ns-stat' in cls and t == 'b':      return 'Stat value', '≤ 6 characters, e.g. "300+"'
    if 'ns-stat' in cls and t == 'span':   return 'Stat label', '2–4 words'
    if 'ns-metric' in cls and t == 'b':    return 'Metric value', '≤ 6 characters'
    if 'ns-metric' in cls and t == 'span': return 'Metric label', '2–4 words'
    if 'ns-step-n' in cls:         return None, None
    if 'ns-step-meta' in cls:      return 'Step time promise', 'e.g. "Within 24 hours"'
    if 'ns-tier-name' in cls:      return 'Tier name', '1–2 words'
    if 'ns-tier-price' in cls:     return 'Tier price', 'full precision, e.g. $8,400.00'
    if 'ns-field-label' in cls:    return 'Form field label', 'a noun, sentence case'
    if 'ns-field-help' in cls:     return 'Form help text', 'one line'
    if 'ns-quote-name' in cls:     return 'Testimonial name', 'real person, with permission'
    if 'ns-quote-role' in cls:     return 'Testimonial role', 'role · organization type'
    if 'ns-person-role' in cls:    return 'Team role', 'what the customer needs to know'
    if 'ns-listing-meta' in cls:   return 'Listing meta', 'label + value'
    if 'ns-crumbs' in cls:         return None, None
    if 'ns-prose-meta' in cls:     return 'Effective date', 'e.g. "Effective 1 October 2026"'
    if 'ns-note' in cls:           return 'Note under table/grid', '1 sentence, ≤ 20 words'
    if 'ns-link' in cls or 'ns-btn' in cls or 'ns-numlist-t' in cls: return 'Link / button label', '≤ 4 words, verb first'
    if 'ns-cta-phone' in cls or 'ns-header-phone' in cls: return None, None
    if t == 'figcaption':          return 'Photo caption (shot brief)', 'what the photo shows, ≤ 6 words'
    if t == 'h1':                  return 'Page title', 'from the sitemap sheet'
    if t == 'h2':                  return 'Section heading', '3–7 words, a claim'
    if t == 'h3':                  return 'Card / item title', '2–5 words'
    if t == 'h4':                  return 'Footer column heading', '1–2 words'
    if t == 'blockquote':          return 'Testimonial quote', '1–3 sentences, verbatim, with permission'
    if t == 'summary':             return 'FAQ question', 'as a customer asks it'
    if t == 'caption':             return 'Table caption', 'instrument + pricing basis'
    if t == 'th':                  return 'Table column header', '1–2 words'
    if t == 'td':                  return 'Table cell', 'service / part no. / price'
    if t == 'li' and 'ns-bullets' in cls: return 'Benefit bullet', 'bold 2–3 word lead + one sentence'
    if t == 'li':                  return 'List item', '1–6 words'
    if t == 'p':                   return 'Paragraph', '1–3 sentences, ≤ 45 words'
    if t == 'b' or t == 'span':    return 'Short text', ''
    return None, None

def text_of(el):
    return re.sub(r'\s+', ' ', ''.join(el.itertext())).strip()

def cls_chain(el, parents):
    return ' '.join(p.get('class', '') for p in parents + [el])

rows, shots, pages = [], [], []
SKIP_CONTAINERS = {'div', 'section', 'ol', 'ul', 'form', 'header', 'figure', 'details', 'table', 'thead', 'tbody', 'tr', 'a'}
for tpl in PAGES.iter('template'):
    name = tpl.get('name'); page_rec = PAGES.find(f".//record[@id='{tpl.get('id')}_page']")
    url = page_rec.find("field[@name='url']").text if page_rec is not None else '?'
    if url == '/home': url = '/'
    nslots = nwords = nimg = 0
    def walk(el, parents, section):
        global nslots, nwords, nimg
        sec = el.get('data-name', section) if el.tag in ('section', 'header') else section
        cls = cls_chain(el, parents)
        if el.tag == 'figure' and 'ns-figure' in el.get('class', ''):
            c = el.get('class', '')
            role = ('Hero photo, 4:3, fills 430px tall' if 'ns-hero' in cls else
                    'Card photo, 3:2, 150px tall' if 'ns-card' in cls else
                    'Portrait, 1:1' if 'ns-person' in cls else
                    'Avatar, 1:1, 44px' if 'ns-quote-avatar' in cls else
                    'Feature photo, 4:3, 380px tall')
            px = {'Hero': '1600×1200', 'Card': '900×600', 'Portrait': '800×800', 'Avatar': '200×200', 'Feature': '1600×1200'}[role.split(' ')[0].rstrip(',')]
            cap = el.find('figcaption'); nimg += 1
            shots.append([url, name, sec, role, px, text_of(cap) if cap is not None else '', 'yes' if 'ns-hero' in cls or 'Feature' in role else 'nice-to-have'])
        if el.tag not in SKIP_CONTAINERS or (el.tag == 'a' and not list(el)):
            own = ''.join(el.itertext()) if el.tag in ('blockquote', 'summary', 'p', 'h1', 'h2', 'h3', 'h4', 'li', 'td', 'th', 'caption', 'figcaption', 'span', 'b', 'a', 'label', 'button', 'small') else ''
            own = re.sub(r'\s+', ' ', own).strip()
            if own and not (el.tag in ('li', 'p', 'label', 'summary') and any(ch.tag in ('h3', 'div', 'a', 'b', 'span') and text_of(ch) == own for ch in el)):
                st, guide = slot_type(el, cls)
                if st:
                    is_lorem = bool(LOREM.search(own))
                    if is_lorem or st in ('Photo caption (shot brief)',):
                        rows.append([url, name, sec, st, own, len(own.split()), guide, 'WRITE' if is_lorem else 'keep'])
                        nslots += 1; nwords += len(own.split())
                    return  # don't descend into styled inline children
        for ch in el:
            walk(ch, parents + [el], sec)
    wrap = tpl.find(".//div[@id='wrap']")
    if wrap is None: continue
    walk(wrap, [], 'Page')
    # SEO slots every page needs
    rows.append([url, name, 'SEO', 'Browser title', '', 0, '≤ 60 characters, page name + Nugget Scientific', 'WRITE'])
    rows.append([url, name, 'SEO', 'Meta description', '', 0, '≤ 155 characters, one sentence, the page\'s promise', 'WRITE'])
    pages.append([url, name, nslots, nwords, nimg])

# footer slots (shared)
for m in re.finditer(r'<h4>([^<]+)</h4>|<p>([^<]+)</p>', FOOTER):
    txt = (m.group(1) or m.group(2)).strip()
    if LOREM.search(txt):
        rows.append(['(all pages)', 'Footer', 'Footer', 'Footer column heading' if m.group(1) else 'Footer blurb', txt, len(txt.split()), '1–2 words' if m.group(1) else 'one sentence, the boilerplate', 'WRITE'])

# Wix copy available? from the crawl index
wix = {}
idx = (W / 'content' / 'wix-export' / 'INDEX.md').read_text()
for line in idx.splitlines():
    m = re.match(r'\| (page|extra) \| \[([^\]]+)\.md\]\([^)]+\) \| (.*?) \| (\d+) \| (\d+) \|', line)
    if m: wix['/' + ('' if m.group(2) == 'home' else m.group(2))] = int(m.group(4))
alias = {'/': '/', '/request-hamilton-service': '/request-hamilton-service', '/contact': '/contact', '/thermofisherkingfisherflex': '/thermofisherkingfisherflex'}
with open(W / 'content' / 'copy-slots.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['page_url', 'page', 'section', 'slot_type', 'current_placeholder', 'placeholder_words', 'guidance', 'status']); w.writerows(rows)
with open(W / 'content' / 'shot-list.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['page_url', 'page', 'section', 'role', 'deliver_at_least_px', 'current_caption', 'needed_for_v1']); w.writerows(shots)
with open(W / 'content' / 'v1-page-decision.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['page_url', 'page', 'copy_slots_to_write', 'placeholder_words', 'photos', 'wix_copy_words_available', 'copy_cost', 'suggested_v1'])
    for url, name, ns, nw, ni in pages:
        wx = wix.get(url, 0)
        cost = 'LOW — migrate Wix copy verbatim' if wx >= 120 else ('MEDIUM — thin Wix page, top up' if wx > 0 else 'HIGH — new page, write from scratch')
        v1 = 'yes' if url in ('/', '/request-hamilton-service', '/contact', '/about-us', '/where-we-serve', '/inventory', '/hamiltonstarservices', '/thermo-kingfisher-flex-96-service', '/service-contracts', '/terms', '/do-not-sell-my-information', '/careers') else ('yes (Wix copy exists)' if wx >= 120 else 'defer')
        w.writerow([url, name, ns, nw, ni, wx, cost, v1])
print(f"copy slots: {len(rows)} rows ({sum(r[5] for r in rows if r[7]=='WRITE')} placeholder words to replace) | shots: {len(shots)} | pages: {len(pages)}")
