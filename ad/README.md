# Blueprint Finance — Graphic Motion Ad

An animated logo ad built to the **BPF Brand Guideline 2024** and Brand Kit.

![poster](blueprint_finance_motion_ad_poster.png)

## Deliverables
| File | Use |
|------|-----|
| `blueprint_finance_motion_ad.mp4` | 1080×1080, 30 fps, 11 s — social feed / web |
| `blueprint_finance_motion_ad.gif` | Lightweight preview |
| `blueprint_finance_motion_ad_poster.png` | Static end-frame |

## The animation
1. **Hero reveal** — the teal "hand / U" icon scales and fades in with a Verdigris glow.
2. **Lockup** — the icon docks to the top and the `blueprint FINANCE` wordmark rises in.
3. **Tagline** — *"Where plans take shape"* with a drawing-in Verdigris accent line.
4. **Call to action** — `www.blueprintfinance.co.nz` in a Verdigris pill.

Throughout: an Oxford Blue gradient with faint blueprint arcs (echoing the logo) and
slowly drifting particles — "plans taking shape."

## Brand compliance
- **Colours:** Oxford Blue 1 `#000824`, Oxford Blue 2 `#0D2045`, Verdigris `#38AEB7`, Platinum `#DDDDDD`
- **Logo:** clear-space respected; full lockup well above the 280 px minimum
- **Type:** main title in sentence case, CTA uppercase (per guideline). Poppins stands in for
  the brand's geometric Sharp Sans where live text is rendered; the wordmark uses the official logo art.

## Rebuild
```bash
pip install pillow numpy imageio-ffmpeg
cd ad && python build_ad.py
```
Logo art (`icon.png`, `wordmark.png`, `logo_white.png`) was extracted from the supplied
brand PDFs and lives in `assets/`.
