# Log

## [2026-12-10] bootstrap | ballistics core
- Ingested the official 0.14.6.0 notes, TarkovGunsmith's ballistics engine (commit 0d298a1) and the tarkov.dev API schema.
- Wrote five concept pages and `tools/ballistics.py`, a Monte Carlo kill curve with plate and soft layers and passing self-checks.
- Recorded two disagreements: the official guaranteed penetration vs Gunsmith's capped curve, and Gunsmith's armor-damage clamp precedence. The tarkov.dev API was down, so the API facts come from its schema only.
