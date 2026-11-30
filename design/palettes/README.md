# Bajovibes palette archive

Not deployed (excluded from the production zip). Kept so we can switch themes quickly.

| File | What it is |
|---|---|
| `deep-sea-champagne-style.css` | Full `assets/css/style.css` from before the redesign (Deep Sea Champagne, no UI upgrade). Same as git tag `palette-deep-sea-champagne`. |
| `upgrade.css` | Shared UI upgrade: floating pill header, framed hero, pill eyebrows, framed tour cards with price chip, glass value cards, dark framed CTA, light footer. |
| `lagoon.css` | Option 1 · Pearl Lagoon (active): lagoon `#0d3b47`, teal `#12909c`, sea glass `#8ee0d4`, pearl `#f1f7f6`. |
| `midnight.css` | Option 2 · Midnight Reef: midnight `#0b1d2e`, cyan `#2fb8c9`, brass `#cfae6b`. Tours and stories become dark sections. |
| `sunset.css` | Option 3 · Komodo Sunset: petrol `#143f5a`, terracotta `#e3704f`, warm sand `#f5ece1`. |

The live `assets/css/style.css` = base styles + `upgrade.css` + `lagoon.css`, appended at the end under "Theme: Pearl Lagoon".

## Switching

- **Back to Deep Sea Champagne:** copy `deep-sea-champagne-style.css` over `assets/css/style.css`, set `theme-color` back to `#0f2536` in `index.html` and `tools/build-pages.py`, bump `style.css?v=`, run `python3 tools/build-pages.py`.
- **Midnight Reef or Komodo Sunset:** in the "Pearl Lagoon palette" block at the end of `style.css`, replace the content with `midnight.css` or `sunset.css`. Bump `?v=`, rebuild pages.
