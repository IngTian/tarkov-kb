---
type: concept
tags: [penetration, armor]
updated: 2026-12-10
---

# Penetration chance

The chance that one round penetrates one armor layer. It depends on three numbers: the round's penetration P, the armor's class, and the armor's durability as a percent d (0–100). Implemented as `pen_chance` in `tools/ballistics.py`.

## Resistance

Armor resistance, called factor A in the community code:

$$A = \left(121 - \frac{5000}{45 + 2d}\right) \cdot \frac{\text{class}}{10}$$

At full durability A ≈ 10.06 × class, which is "about class × 10" in the official wording. A falls slowly at first and then fast. For a class 4 armor, A ≈ 40.2 at 100%, 38.1 at 75%, 34.6 at 50%, 24.9 at 20% and 12.0 at 5% (computed with `resistance`). Source: [[tarkov-gunsmith-ballistics]] (`CalculateFactor_A`). The rule that damaged armor resists less is official ([[bsg-patch-0-14-6-0]]).

## The curve

| Region | Chance to penetrate | Source |
|---|---|---|
| armor at 0 durability | 1 | Gunsmith |
| P ≥ A + 15 | 1 (guaranteed) | official 0.14.6.0 |
| A ≤ P < A + 15 | $\left(100 + \dfrac{P}{0.9A - P}\right) / 100$, rising from 0.90 toward 1 | Gunsmith |
| A − 15 < P < A | $0.4\,(A - P - 15)^2 / 100$, rising from 0 to 0.90 | Gunsmith |
| P ≤ A − 15 | 0 | Gunsmith |

The two middle pieces meet at exactly 0.90 when P = A. A round therefore goes from never penetrating to penetrating 90% of the time across 15 points of penetration, and penetrates every time from 15 points above A.

**Sources disagree on the top region.** Gunsmith's code has no guaranteed band: above A its curve keeps rising toward about 99% and never reaches 1. The official notes say P ≥ A + 15 always penetrates. The official rule is better supported, so `pen_chance` applies it by default; pass `guaranteed_margin=None` to get Gunsmith's curve ([[tarkov-gunsmith-ballistics]] § disagreements).

## What this leaves out

- **Penetration spread.** Each round's penetration varies a little around its listed value. The API exposes the spread as `penetrationPowerDeviation`, but no public formula says how it is drawn.
- **Penetration loss over distance.** Penetration falls as the bullet slows. The rule is official, but no public formula exists. For long shots, treat the listed penetration as an upper bound.
- **Ricochet and angle.** Helmets have ricochet parameters (`ricochetX/Y/Z` in [[tarkov-dev-api]]), and the angle of impact matters. Neither is modeled here.

## Sources

- [[bsg-patch-0-14-6-0]]
- [[tarkov-gunsmith-ballistics]]
