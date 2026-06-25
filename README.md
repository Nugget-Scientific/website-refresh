# Nugget Scientific — Homepage Redesign Directions

Three full, mobile-responsive homepage concepts for the Nugget Scientific website
refresh, plus a comparison landing page to flip between them.

**Live:** https://nugget-scientific.github.io/website-refresh/

## Pages

| File | Direction | Notes |
|------|-----------|-------|
| `index.html` | Compare Directions | Landing page linking to all three |
| `direction-a-uptime.html` | **A · Uptime** | Refined light — Swiss precision, warm whites, disciplined cyan |
| `direction-b-steel.html` | **B · Steel** | Premium dark industrial — charcoal steel, electric cyan, spec readout |
| `direction-c-response.html` | **C · Response** | Bold & energetic — oversized type, cyan blocks, speed-forward |

`assets/` holds the logo and decorative gear graphics.

## Source

Imported from the Claude Design project *Nugget Scientific Website Redesign* and
converted from the `.dc.html` canvas format to standalone static HTML — the
prototype runtime (`support.js`, `<x-dc>`/`<helmet>`, reactive `{{ }}` bindings)
was replaced with plain HTML/CSS and a few lines of vanilla JS for the mobile menu.

Static site — no build step. Open any HTML file directly or serve the folder.
