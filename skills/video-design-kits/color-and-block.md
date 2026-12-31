# Color & Block design kit

Visual reference: `color-and-block.html` (five interactive 16:9 layouts with live timing and sample data).

## Principles
1. One saturated color field per scene. Change background between chapters; use one accent color per scene. Reserve the multicolor gradient fill for passage of time only.
2. Write the finding first. One short headline names the takeaway and accents only the key figure or range. Put context on the next line and let one chart carry the rest of the frame.
3. Shapes encode quantities. Each block, dot, bar, or stripe stands for a real unit on a shared scale or zero baseline.
4. Reveal once and hold. Bring the headline and data in with one smooth sweep, then hold still while speaking.

## Scene palettes (background / foreground / accent)
- Runs (concurrent overlap): `#153CC6` / `#FFFFFF` / `#7DE3FF`
- Blocks (stacked daily peak): `#B81D0C` / `#FFF6EC` / `#FFD9A0`
- Dots (100-dot rank grid): `#2B1166` / `#F7F2FF` / `#F5C2FF`
- Hours (24h rhythm): `#FFF3E2` / `#191412` / `#C2410C` (daylight fill `#4C1D95 -> #6D28D9 -> #BE123C -> #EA580C -> #FBBF24 -> #EA580C -> #4C1D95`)
- Compare (benchmark duration): `#000000` / `#FFFFFF` / `#FF9CF1` (winning stripes `#BD41B5`, baseline `#8C8C92`)

## Typography
Family: `"Inter"` variable font (preloaded offline in Remotion alongside Geist; reference it with `fontFamily` and do not add `@font-face` or font URLs; fallback `Geist Sans, system-ui, sans-serif`), `font-feature-settings: "cv09" 1, "cv11" 1`, tabular numerals for all changing or aligned numbers.
Scale for 1920x1080 (size / line-height / letter-spacing / weight):
- headline: 121px / 1.0 / -0.05em / 700 (max 2 lines, balanced wrap)
- detail: 50px / 1.18 / -0.026em / 600 at 78% foreground opacity
- chart & footer labels: 26px / 1.15 / -0.02em / 550
Scale proportionally for other canvases (including 4:3, 3:4, and 9:16 covers).

## Layout & five chart patterns
16:9 safe frame at 1920x1080: 84px left/right margin (4.4%), 76px top (7%), 86px bottom (8%).
- **Runs:** horizontal bars converging on a vertical peak cursor (64% width), live counter, then end tails.
- **Blocks:** stacked equal-unit columns on a shared baseline (1/2/5/10 scale), peak column in accent color.
- **Dots:** 20x5 grid (100 dots) starting lit and dimming to leave the top N% accented.
- **Hours:** full-bleed 24-hour smooth cubic area curve, shaded quiet window, single peak pin.
- **Compare:** two zero-baselined groups of N horizontal stripes growing at equal speed; winning group accented, percentage delta shown when the slower bar finishes.
For thumbnails, adapt one scene palette to a bold headline plus one geometric mark or data block clear of the presenter cutout.

## Motion (Remotion frames, never CSS)
Easing: `Easing.bezier(0.22, 1, 0.36, 1)`.
Masked headline rise (~900 ms), detail fade (~320 ms delay), data sweep/drop/countdown (~1.3 to 2.2 s), slide wipe (~480 ms), then hold still while speaking.

## Before returning, confirm
Does the headline state one finding with the matching figure accented? Does every repeated shape stand for a real unit? Is only one scene palette active? Are all elements clear of speaker bounds (or the cover cutout)?
