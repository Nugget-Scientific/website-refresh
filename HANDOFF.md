# Nugget Scientific website rebuild — handoff

**Written 2026-09-28. Read this first, then `git log` in both repos before touching anything.**

Replacing the Wix site at nuggetscientific.com with a site built on Odoo Website, so it shares a
database with the ERP ("Wyatt", wyatt.nuggetscientific.com, Odoo 19 Enterprise on Odoo.sh project
`nugget-erp`). Owner: Noah Weaver (noah@nuggetscientific.com). Target launch was **2026-10-01**.

## Read this before you do anything

Three rules have been established by the owner. Breaking any of them wastes real work.

1. **Claude writes no website copy.** Noah, verbatim: *"as a rule you are not allowed to write a
   single word of copy on the website. Use Lorem text for everything until I give you human written
   copy."* He also said of copywriting, *"I refuse to use Claude to do this."* The agreed reading:
   Lorem ipsum everywhere; the only real words allowed are page and link names from the sitemap sheet,
   plain facts (phone, email, address, hours, copyright), text copied verbatim from the existing Wix
   site, and text copied verbatim from a document the team wrote (the contract-process PDF). When in
   doubt, write Lorem and flag it. Do not "improve" a Lorem line into English.
2. **The mockup is the reference.** When Noah points at a design, match it exactly rather than
   applying the brand kit's stricter rules. The approved design is Direction A:
   https://nugget-scientific.github.io/website-refresh/direction-a-uptime.html — port its values 1:1
   and compare side by side. This was learned the hard way after "they're still just nowhere near the same".
3. **Odoo.sh builds fail on any ERROR in the log.** The sandbox branch is a persistent copy of the
   production database running in test mode. Never delete a module folder that is installed on that
   database, because the loader logs `Some modules are not loaded` as an ERROR and the build fails.
   Retire a module by emptying it into a shell instead (see `nugget_website_placeholder`).

## Where everything lives

| Thing | Location |
|---|---|
| Website repo (this one) | `~/sites/nugget-website-refresh` → github.com/Nugget-Scientific/website-refresh |
| Published pages | https://nugget-scientific.github.io/website-refresh/ (Pages from `main`, root) |
| Component gallery | https://nugget-scientific.github.io/website-refresh/components/ |
| Odoo modules repo | `~/sites/odoo-playground/Nugget-ERP` → Odoo.sh project `nugget-erp`, branch `sandbox` |
| Theme module | `~/sites/odoo-playground/Nugget-ERP/theme_nugget` (19.0.2.3.0) |
| Shop module | `~/sites/odoo-playground/Nugget-ERP/nugget_website_shop` (19.0.1.0.0, never deployed) |
| Sandbox site | https://nugget-erp-sandbox-38393760.dev.odoo.com (build URL changes; get the current one from Odoo.sh) |
| Local Odoo | `~/sites/odoo-playground`, db `nugget_web` |
| Project memory | `~/.claude/projects/-Users-noahweaver-sites-nugget-website-refresh/memory/` |

Google Drive (shared drive, parent `0AJOlhUiETjYgUk9PVA`):

| Document | ID |
|---|---|
| Nugget Sitemap (source of truth for pages and names) | `1YAERXJYJIp3o4xMS0HFhDTN5khtbTKSbVoAZTiPOM38` |
| Website copy brief — V3 (the team types copy here) | `1oxPnB3YRNAUBLKDvo1ParXAgT0d-EGPWJP9lfZO0oU8` |
| Website shot list — photos needed | `1C0F9O-RAzP5X97iVVFqdyFqPYILxsc1o19TZaxzKsmU` |
| Website V1 page decision | `1T2Sa77yxhokpmcaoeZJfQk4NJfNAJB38QM_NBn0rvI4` |

## State as of 2026-09-28

**Built and deployed to the sandbox.** All 25 sitemap pages exist in the Direction A skin, every word
Lorem. Header, footer, menus, redirects, and the homepage served at `/` are all configured by the
module itself, so a fresh install or update reconfigures the site with no manual steps.

**Built but NOT deployed.** The `sandbox` branch is **6 commits ahead of `origin/sandbox`**. That
includes `theme_nugget 2.3.0` (the Service Contract Process chart on /service-contracts) and all three
`nugget_website_shop` commits. Verified today: the sandbox page has no chart markup, so the push never
happened. Pushing the theme is pre-authorised; pushing the shop is not, because it changes checkout
behaviour and Noah has not made the pricing decisions yet. Those two are tangled in one branch and need
separating before a push. The branch also carries an unrelated ERP commit (`nugget_survey_feedback 1.1.0`).

**Not started.** Copy. I read the copy doc today and **every slot is still empty**. No photos have been
supplied either. With the launch three days out, the realistic paths are to slip the date, or to launch
a subset of pages using the existing Wix text migrated verbatim, which is allowed under the copy rule.
That is Noah's call, not yours. Raise it early rather than building around it.

**Uncommitted work in the modules repo that is not yours.** `nugget_service_requests` has modified
files and `nugget_client_analytics` is untracked. Leave them alone; do not sweep them into a commit.

**Uncommitted deletions in this repo.** `README.md`, `direction-b-steel.html`, `direction-c-response.html`
are deleted in the working tree but still committed, so the published site still serves the B and C
mockups. `index.html` links to them. Do not stage those deletions casually; either restore the files or
remove the links in the same change.

## How the machinery fits together

The site is generated, not hand-written. Four files matter.

- **`theme_nugget/tools/gen_pages.py`** builds every page. Small functions (`pagehead`, `split`,
  `steps`, `tiers`, `faq`, `leadform`, `cta`, `contract_flow`, …) emit the kit's markup; `PAGES` lists
  the 25 pages and the blocks each is made of. Running it rewrites `theme_nugget/data/pages.xml`.
  Never hand-edit `pages.xml`; edit the generator and re-run it.
- **`content/tools/brief_v2.py`** builds the copy brief. `B` is the block library, 21 blocks with their
  purpose and copy slots. `PAGES` is the per-page composition. It writes `content/copy-brief-v3.html`,
  which gets uploaded to Drive as a Google Doc with `contentMimeType: text/html`.
- **`content/tools/gallery.py`** builds the published component gallery. It executes the two files above
  to get real markup and real block names, then mirrors the compiled theme CSS and icon fonts out of the
  running local Odoo into `components/assets/`. Run it from the repo root with local Odoo up.
- **`content/tools/inventory.py`** produces the shot list and V1 page decision CSVs.

The block names in `brief_v2.py`, the `SLOTS` labels in `gallery.py`, and the labels in the Google Doc
must stay identical. That shared vocabulary is what lets the team say "put a Pricing table here" and have
it mean something.

### Turning typed copy into pages

This is the next real task, and it has not been built yet. The contract:

- Read the doc with Drive `read_file_content`; it comes back as markdown.
- `## <Page name> **/url**` starts a page. The `/url` is the key.
- The first numbered list after "Composition" is the ordered block list. Names must match `B`.
- `### N · <Block>` then `**Label:** text` lines are the slots. A blank slot means omit that element.
- Grey "Your current Wix copy" boxes are reference for the writer. Never place them automatically.
- Ten pages are deferred and show composition only.

Then extend `gen_pages.py` to build a page from that spec instead of from Lorem, regenerate, update
locally, eyeball it, and deploy.

## Recipes

**Local Odoo** (no auto-reload; restart after any asset or manifest change):

```
cd ~/sites/odoo-playground
./venv/bin/odoo -c odoo.conf -d nugget_web --db-filter='^nugget_web$'
./venv/bin/odoo -c odoo.conf -d nugget_web -u theme_nugget --stop-after-init   # after data changes
```

**Regenerate pages and the gallery:**

```
cd ~/sites/odoo-playground/Nugget-ERP/theme_nugget && python3 tools/gen_pages.py
cd ~/sites/nugget-website-refresh && python3 content/tools/gallery.py    # needs local Odoo running
```

**Screenshots.** Chrome's `--window-size` lies below about 500px, so phone checks need real device
metrics over the DevTools protocol. `--screenshot` renders from the top of the page at the window size,
so to see a band further down, render to a chosen height and crop the bottom with `sips`.

**Deploy to the sandbox.** Commit to the `sandbox` branch of the modules repo and push; Odoo.sh builds
it. Bump the manifest version, because data files only reload on a version change. Work that must run on
the existing sandbox database goes in `migrations/<version>/post-migrate.py`, since `post_init_hook`
only fires on a fresh install. Watch the build log; any ERROR fails it. Old build URLs keep serving old
code, so confirm the current URL in Odoo.sh before judging a deploy.

## Decisions waiting on Noah

1. **The launch date**, given no copy exists. Slip, or launch a subset on migrated Wix text.
2. **eCommerce at launch.** Buy-now versus quote-only per product; whether to offer pickup and PayPal;
   whether to push `nugget_website_shop` to the sandbox at all. Production already has Stripe, FedEx and
   UPS REST, and AvaTax. AvaTax commits documents, so switch Avalara to its test environment before any
   sandbox checkout test.
3. **Which phone number is correct.** The theme uses (713) 496-2233; the Wix contact page says
   (713) 570-6230. One of them is wrong on a page a customer will call.
4. **Photos.** Twenty hero and feature shots are needed for the V1 pages; the shot list sheet has sizes.

## Before launch, whenever it happens

- Uninstall `nugget_website_placeholder` on production, in Apps, before merging sandbox into main.
- Page titles and meta descriptions, once copy lands.
- Point the site forms at CRM; `website_crm` is already installed on production.
- Apply the redirect map for the Wix URLs that have no new equivalent: `content/redirect-map.csv`.
- DNS cutover: Google Cloud DNS, `www` CNAME to `nugget-erp.odoo.com`, apex redirect. Decide whether
  Odoo moves to the apex domain or the site is served alongside Wyatt.

## Memory

The project memory directory holds one file per durable fact, indexed by `MEMORY.md`, and it loads
automatically in this project directory. Current entries cover the launch, the copy rule, the mockup
rule, the theme module, Odoo.sh build rules, the copy workflow, the eCommerce plan, the design system,
the component gallery, and the GitHub deploy setup. Update them when something here stops being true.
