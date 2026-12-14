> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Depends On:** [Armor Resistance](Armor%20Resistance.md)
> **Sources:** [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md), [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md)
> **Code:** `pen_chance`, `reduction` in `tools/ballistics.py`; figures from `tools/figures.py`

# Summary

Whether a round goes through an armor layer depends on how its penetration $P$ compares with the layer's resistance $A$ ([Armor Resistance](Armor%20Resistance.md)):

- **More than 15 below $A$:** it never penetrates.
- **The 15 points just below $A$:** the chance climbs from 0 to 90% along a parabola. The climb is slow at first and steep at the end: 5, 10 and 15 points into the band give 10%, 40% and 90%.
- **From $A$ to $A + 15$:** the chance creeps from 90% toward 99%, reaching about 97% just below $A + 15$.
- **$A + 15$ or more:** it always penetrates.

So penetration below $A$ is worth far more than penetration above it. Fifteen points below $A$ buy 0 → 90%; fifteen points above buy only 90 → 97%.

Damaged armor resists less ([Armor Durability Damage](Armor%20Durability%20Damage.md)), so every hit on armor makes the next round more likely to get through. A round that does get through is weakened before it meets the next layer ([Damage Through Armor](Damage%20Through%20Armor.md)), so on a plated zone what counts is the chance through both the plate and the soft armor behind it.

> [!abstract] In one line
> A round needs penetration near the resistance to have a real chance, and resistance + 15 to be sure. Below the resistance every point counts; above it, few do.

# Formula

> [!formula] Chance to penetrate one layer
> With round penetration $P$ and layer resistance $A$:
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

> [!formula] The shape of each piece
> - **Below $A$:** with $x = P - (A - 15)$, the points into the band, the chance is $0.4\,x^2 / 100$. That is a parabola from 0 at $x = 0$ to 90% at $x = 15$.
> - **Above $A$:** the chance is $1 - \dfrac{1}{100} \cdot \dfrac{P}{P - 0.9A}$. The fraction falls toward 1 as $P$ grows, so the chance approaches 99% and never reaches 100% on its own. Only the official rule at $A + 15$ takes it to 100%, a jump of about 3 points.
> - **A 50% chance** needs $0.4\,x^2 / 100 = 0.5$, so $x = \sqrt{125} = 11.2$ and $P = A - 3.8$.

> [!formula] Through a plate and the soft armor behind it
> $$P(\text{both}) = p\big(P;\ A_{\text{plate}}\big) \cdot p\big(r \cdot P;\ A_{\text{soft}}\big)$$
> where $p$ is the one-layer chance above and $r = \operatorname{clamp}\big(P / (A_{\text{plate}} + 12),\ 0.6,\ 1\big)$ is the weakening from [Damage Through Armor](Damage%20Through%20Armor.md).

# Worked example

> [!example] Illustrative class 4 armor, at full and at half durability
> Resistance is 40.2 at 100% durability and 34.6 at 50%.
>
> ![penetration class4](../assets/Mechanics/penetration-class4.png)
>
> | Round penetration | Chance at 100% | Chance at 50% |
> |---|---|---|
> | 25 | 0% | 12% |
> | 30 | 9% | 43% |
> | 35 | 38% | 91% |
> | 40 | 87% | 95% |
> | 45 | 95% | 97% |
> | 50 | 96% | 100% |
> | 55 | 97% | 100% |
>
> Losing durability slides the whole curve left: a round that barely scratches fresh armor penetrates worn armor almost every time.

> [!example] Illustrative: a class 5 plate, alone and over class 3 soft armor
> The dots mark the penetration needed for a 25%, 50% and 75% chance at each plate durability.
>
> ![penetration class5 plate](../assets/Mechanics/penetration-class5-plate.png)
>
> Through the plate **and** a new class 3 soft armor behind it (solid), against the plate alone (dashed):
>
> ![penetration class5 plus soft3](../assets/Mechanics/penetration-class5-plus-soft3.png)
>
> Penetration needed for each chance (soft armor kept at 100%):
>
> | Plate durability | Plate $A$ | Layers | 25% | 50% | 75% | 90% |
> |---|---|---|---|---|---|---|
> | 100% | 50.3 | plate alone | 43.2 | 46.5 | 49.0 | 50.3 |
> | 100% | 50.3 | plate + soft | 43.6 | 46.7 | 49.2 | 52.2 |
> | 75% | 47.7 | plate alone | 40.6 | 43.9 | 46.4 | 47.7 |
> | 75% | 47.7 | plate + soft | 41.7 | 44.2 | 46.6 | 49.7 |
> | 50% | 43.3 | plate alone | 36.2 | 39.4 | 42.0 | 43.3 |
> | 50% | 43.3 | plate + soft | 38.7 | 40.5 | 42.4 | 45.8 |
> | 25% | 34.2 | plate alone | 27.1 | 30.4 | 32.9 | 34.2 |
> | 25% | 34.2 | plate + soft | 33.3 | 35.2 | 36.8 | 39.1 |
>
> - **The band is narrow.** Against a fresh plate, 43.2 penetration gets through a quarter of the time and 49.0 three quarters of the time.
> - **On a fresh plate the soft armor barely matters** (46.5 → 46.7 for 50%). A round strong enough to beat a fresh class 5 plate keeps enough penetration for class 3 soft armor.
> - **On a worn plate the soft armor becomes the wall.** At 25% plate durability, a round with penetration 30 gets through the plate 47% of the time but through both layers only 3.5%. A weak round that squeaks past a worn plate is cut to about 0.65× its penetration and arrives well below the soft armor's resistance.

# Caveats

> [!warning] Sources disagree at the top of the curve
> Gunsmith's code never reaches 100% while the armor has durability left; its curve approaches about 99%. The official 0.14.6.0 notes say penetration 15 or more above resistance always penetrates. The official rule is better supported, so `pen_chance` applies it by default. `guaranteed_margin=None` gives Gunsmith's curve.

> [!warning] Soft armor wears too
> The two-layer example keeps the soft armor at full durability. In a long fight it loses durability as well, which pulls the two-layer chances back toward the plate-alone ones.

> [!warning] Not modeled
> - **Penetration spread.** Each round's penetration varies a little around its listed value. The API exposes the spread as `penetrationPowerDeviation`, but no public formula says how it is drawn.
> - **Loss over distance.** Penetration falls as the bullet slows. That is official, but no formula has been published. For long shots, treat the listed penetration as an upper bound.
> - **Ricochet and angle.** Helmets have ricochet parameters, and the angle of impact matters.
