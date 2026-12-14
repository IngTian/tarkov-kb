> [!info]
> **Type:** Log · Append-only history, newest last.
> **Tags:** #Type/Log

## [2026-12-10] bootstrap | ballistics core
- Ingested the official 0.14.6.0 notes, TarkovGunsmith's ballistics engine (commit 0d298a1) and the tarkov.dev API schema.
- Wrote five mechanic pages and `tools/ballistics.py`, a Monte Carlo kill curve over plate and soft layers, with passing self-checks.
- Recorded two disagreements: the official guaranteed penetration vs Gunsmith's capped curve, and Gunsmith's armor-wear clamp precedence. The tarkov.dev API was down, so its facts come from the schema only.

## [2026-12-11] edit | Obsidian styling and readable pages
- Added the Minimal theme, Minimal Settings, callout and table styles, and page templates in `_templates/`.
- Moved to Title Case pages in `Mechanics/` and `Sources/`, with an info brief, a one-line takeaway, formula callouts and a worked example on each mechanic. `index.md` and `overview.md` were merged into [Start Here](Start%20Here.md).
- Every worked-example number was computed with `tools/ballistics.py`.

## [2026-12-11] ingest | ammo and armor database
- Added `tools/build_data.py`, which reads tarkov.dev's live data cache and writes `db/` (CSV and JSON) and the [Ammo](Data/Ammo.md), [Armor Plates](Data/Armor%20Plates.md), [Body Armor](Data/Body%20Armor.md) and [Helmets](Data/Helmets.md) tables: 193 rounds, 38 plates, 108 vests and rigs, 126 helmets and shields.
- Cross-checked against [eftarkov.com](Sources/eftarkov.com.md): 192 rounds in both, zero differences in penetration, damage or armor damage.
- Settled the `bluntThroughput` units (a fraction), and found ceramic destructibility is 0.6 live against Gunsmith's 0.55.

## [2026-12-11] edit | Anatomy of a Hit and the combat model
- Added [Anatomy of a Hit](Mechanics/Anatomy%20of%20a%20Hit.md), the main explainer: one M855A1 round into a 6B13 M with a Granit 4 plate, in nine steps from accuracy to the death check, every number computed and hand-checked.
- Added `tools/combat.py`: accuracy profiles, armor stacks per spot, helmet ricochet (the angle curve from the data, with cos²z for grazing hits), limb damage spreading, and a Monte Carlo time to kill.
- Ricochet's formula and the blacked-out-limb factors are marked as unverified until better sources are found.

## [2026-12-11] ingest | bots, time to kill, and the duel
- Ingested the SPT database (the 0.16.9 project and a 1.3.5 fork) and the community's reading of the decompiled bot-aiming code, cross-checked against SAIN. Added [How Bots Shoot](Mechanics/How%20Bots%20Shoot.md), [Bots](Data/Bots.md), [SPT Database](Sources/SPT%20Database.md) and [Bot AI Code](Sources/Bot%20AI%20Code.md).
- Added [Time to Kill](Mechanics/Time%20to%20Kill.md): you against Tagilla, Tagilla against you, and P(win). Added `duel`, bot health, deliberate misses, random first-shot delays, reloads and per-pellet buckshot to `tools/combat.py`.
- Corrections: the live game is 1.3.5, not 1.0, so every page was relabelled. The blacked-out-part factors now come from the game data (source × received 0.7, an inference), which raised M855's median rounds to kill Tagilla from 70 to 77.

## [2026-12-11] query | stash layout
- Added [Stash Layout](Mechanics/Stash%20Layout.md): the stash as an optimization problem (minimize expected actions to retrieve an item), its simplifications, and the result that ranking items by use per cell is within one item's usage share of the best layout.
- Toy examples checked by trying every plan. Further reading covers knapsack, warehouse slotting, rectangle packing and move-to-front.

## [2026-12-14] edit | armor resistance split from penetration chance
- Split [Armor Resistance](Mechanics/Armor%20Resistance.md) out of [Penetration Chance](Mechanics/Penetration%20Chance.md): the resistance curve by class and durability, the share kept (the same for every class), and how fast it drops.
- [Penetration Chance](Mechanics/Penetration%20Chance.md) gains the shape of each piece (a parabola below the resistance, a curve toward 99% above it), the two-layer chance, and class 5 plate figures with and without class 3 soft armor. Added `tools/figures.py` and `assets/Mechanics/`.
- Correction: class 4 armor at 50% durability against penetration 40 is 95%, not 96%.

## [2026-12-14] query | choosing ammo
- Added [Choosing Ammo](Mechanics/Choosing%20Ammo.md): choose penetration for the armor you expect, then maximize damage; separate magazines by target instead of mixing rounds.
- Worked examples: M855A1 against M856A1 on a Granit 4 and Tagilla's Cult Termite as the plate wears; M855A1, M856A1 and M855 against AI PMC armor; FMJ, M855 and M855A1 against scav armor (scav gear from player experience, flagged).

## [2026-12-14] edit | tracer tip
- [Choosing Ammo](Mechanics/Choosing%20Ammo.md): tracers belong at the end of the magazine as an empty warning, 3–5 rounds; spreading 1 in 6 through it costs 6–15% expected damage on plates unless the tracers improve your aim by at least that much.

## [2026-12-14] edit | ricochet page
- Added [Ricochet](Mechanics/Ricochet.md): how the impact angle is measured (diagram), the chance as a straight line from $x$ at the threshold $z$ to $y$ at a full graze, and how rarely hits on a round helmet graze enough.
- Recorded a competing player-reported claim (ricochet only between 43.5° and 75°, zero outside); its source isn't located yet, so the existing model stays the default. Added the ricochet figures to `tools/figures.py`.

## [2026-12-14] edit | relative links for GitHub
- Converted every `[[wikilink]]` and `![[embed]]` to a relative markdown link or image path, so links and figures work on GitHub as well as in Obsidian. `tools/build_data.py` now generates the same form.
- [AGENTS.md](AGENTS.md) states the convention; `.obsidian/app.json` makes Obsidian insert relative markdown links; [README.md](README.md) recommends reading in Obsidian.

## [2026-12-14] edit | wear and damage through armor, worked hit by hit
- [Armor Durability Damage](Mechanics/Armor%20Durability%20Damage.md): wear per hit is the same on every hit and grows with penetration squared; M855A1 into a Granit 4 hit by hit (ceramic and steel), and a weaker round that does nothing for 5 hits.
- [Damage Through Armor](Mechanics/Damage%20Through%20Armor.md): when blunt damage applies, where its factor bottoms out, M855A1 through plate and soft armor hit by hit, and head hits to kill Tagilla through his mask for four rounds.
