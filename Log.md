> [!info]
> **Type:** Log · Append-only history, newest last.
> **Tags:** #Type/Log

## [2026-12-10] bootstrap | ballistics core
- Ingested the official 0.14.6.0 notes, TarkovGunsmith's ballistics engine (commit 0d298a1) and the tarkov.dev API schema.
- Wrote five mechanic pages and `tools/ballistics.py`, a Monte Carlo kill curve over plate and soft layers, with passing self-checks.
- Recorded two disagreements: the official guaranteed penetration vs Gunsmith's capped curve, and Gunsmith's armor-wear clamp precedence. The tarkov.dev API was down, so its facts come from the schema only.

## [2026-12-11] edit | Obsidian styling and readable pages
- Added the Minimal theme, Minimal Settings, callout and table styles, and page templates in `_templates/`.
- Moved to Title Case pages in `Mechanics/` and `Sources/`, with an info brief, a one-line takeaway, formula callouts and a worked example on each mechanic. `index.md` and `overview.md` were merged into [[Start Here]].
- Every worked-example number was computed with `tools/ballistics.py`.

## [2026-12-11] ingest | ammo and armor database
- Added `tools/build_data.py`, which reads tarkov.dev's live data cache and writes `db/` (CSV and JSON) and the [[Ammo]], [[Armor Plates]], [[Body Armor]] and [[Helmets]] tables: 193 rounds, 38 plates, 108 vests and rigs, 126 helmets and shields.
- Cross-checked against [[eftarkov.com]]: 192 rounds in both, zero differences in penetration, damage or armor damage.
- Settled the `bluntThroughput` units (a fraction), and found ceramic destructibility is 0.6 live against Gunsmith's 0.55.
