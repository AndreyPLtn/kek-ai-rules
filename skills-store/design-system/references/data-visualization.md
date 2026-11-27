# Data colors, charts and maps

Use only when a change affects data presentation or its encodings. Treat value-to-color mappings,
category identities, units, thresholds and legends as meaning-bearing contracts, distinct from
decorative application chrome. Inspect their actual owner rather than imposing a GIS architecture.

## Match the encoding to the data

- Ordered magnitude may use a sequential scale whose lightness communicates progression.
- Deviation around a meaningful midpoint may use a diverging scale. Preserve the actual midpoint,
  thresholds and asymmetric data distribution rather than forcing visual symmetry.
- Nominal categories need distinguishable categorical encodings without inventing a numerical order.
  Keep category identity stable across related views, filters and reloads where comparison requires it.

Preserve meaningful breaks, units, precision and missing/no-data states. Zero is not missing data.
Do not invent counts, ranges or distributions for a polished demo and present them as real results.
Use representative fixtures with honest labels when actual data is unavailable.

## Keep the visual explanation consistent

Verify that legend, tooltip, labels, table and rendered marks describe the same mapping. Selection,
hover, focus and error highlights should be distinguishable without silently redefining a category
or obscuring its underlying value. A global theme update must not recolor a palette independently
of its legend or approved domain meaning.

Check common color-vision differences and provide appropriate labels, symbols, patterns, line styles
or an accessible data alternative. Consider mark size, overlapping marks and adjacency: an attractive
palette in isolation may not distinguish neighboring areas or small lines.

For maps, assess relevant basemaps, satellite imagery, zoom, clustering and overlay opacity. Use
appropriate outlines/halos or other encodings when needed for changing backgrounds. For charts,
preserve scales and comparison integrity; do not exaggerate a difference through an unexplained
axis or unrelated visual emphasis. Separate UI controls from the data they manipulate.

Verify the affected data states, themes, selections and legends in the rendered view. State unresolved
domain assumptions instead of changing an existing meaning to fit the application's accent color.

Reference: [ColorBrewer scheme types](https://colorbrewer2.org/learnmore/schemes_full.html).
