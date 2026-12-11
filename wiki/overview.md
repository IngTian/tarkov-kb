# Overview

What the wiki covers, as of 2026-12-10 (game version 1.0).

**Covered: ballistics against armor.** It covers [[penetration-chance]] (official guaranteed-penetration rule plus the community curve), [[armor-durability-damage]] (a regression fit), [[damage-through-armor]] (penetration reduction, blunt damage, plate then soft armor) and the thorax and head parts of [[body-hit-zones]]. [[hits-to-kill]] ties them into a kill curve, computed by `tools/ballistics.py`.

**Thin or missing:**
- Penetration spread, and penetration and damage loss over distance. Both are confirmed to exist, but no public formula is known.
- Ricochet and impact angle, helmets and face shields.
- Blacked-out-limb multipliers other than legs, and HP for the stomach and arms (unverified).
- Bleeds, buckshot (`projectileCount`), and limb damage passing through to the thorax.
- A live check of `bluntThroughput` units and material destructibility against the API, which was down when this was written.
