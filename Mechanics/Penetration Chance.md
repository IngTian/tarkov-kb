> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Sources:** [[BSG Patch 0.14.6.0]], [[TarkovGunsmith Ballistics Engine]]
> **Code:** `resistance`, `pen_chance` in `tools/ballistics.py`

# Summary

Every armor layer has a **resistance**, about 10 × its armor class when the armor is intact, and lower as it loses durability. Whether a round goes through depends on how its penetration compares with that resistance:

- More than 15 below the resistance: it never penetrates.
- Across the 15 points just below the resistance: the chance climbs steeply from 0 to 90%.
- At or above the resistance: 90% or more.
- 15 or more above the resistance: it always penetrates.

Because damaged armor resists less, every hit that lands on armor makes the next round more likely to get through (see [[Armor Durability Damage]]).

> [!abstract] In one line
> A round needs penetration near 10 × the armor class to have a real chance, and 10 × class + 15 to be sure.

# Formula

> [!formula] Resistance
> With durability $d$ as a percent (0–100):
> $$A = \left(121 - \frac{5000}{45 + 2d}\right) \cdot \frac{\text{class}}{10}$$
> At full durability $A \approx 10.06 \times \text{class}$.

> [!formula] Chance to penetrate one layer
> With round penetration $P$:
>
> | Region | Chance | Source |
> |---|---|---|
> | armor at 0 durability | 1 | Gunsmith |
> | $P \geq A + 15$ | 1 | official 0.14.6.0 |
> | $A \leq P < A + 15$ | $\left(100 + \dfrac{P}{0.9A - P}\right) / 100$ | Gunsmith |
> | $A - 15 < P < A$ | $0.4\,(A - P - 15)^2 / 100$ | Gunsmith |
> | $P \leq A - 15$ | 0 | Gunsmith |
>
> The two middle rows both equal exactly 0.90 at $P = A$.

# Worked example

> [!example] Illustrative class 4 armor, at full and at half durability
> Resistance is 40.2 at 100% durability and 34.6 at 50%.
>
> | Round penetration | Chance at 100% | Chance at 50% |
> |---|---|---|
> | 25 | 0% | 12% |
> | 30 | 9% | 43% |
> | 35 | 38% | 91% |
> | 40 | 87% | 96% |
> | 45 | 95% | 97% |
> | 50 | 96% | 100% |
> | 55 | 97% | 100% |
>
> Half the durability gone moves every round up a band: a round that barely scratches fresh armor penetrates worn armor almost every time.

# Caveats

> [!warning] Sources disagree at the top of the curve
> Gunsmith's code never reaches 100% while the armor has durability left; its curve approaches about 99%. The official 0.14.6.0 notes say penetration 15 or more above resistance always penetrates. The official rule is better supported, so `pen_chance` applies it by default. `guaranteed_margin=None` gives Gunsmith's curve.

> [!warning] Not modeled
> - **Penetration spread.** Each round's penetration varies a little around its listed value. The API exposes the spread as `penetrationPowerDeviation`, but no public formula says how it is drawn.
> - **Loss over distance.** Penetration falls as the bullet slows. That is official, but no formula has been published. For long shots, treat the listed penetration as an upper bound.
> - **Ricochet and angle.** Helmets have ricochet parameters, and the angle of impact matters.
