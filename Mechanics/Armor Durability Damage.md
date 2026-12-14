> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Depends On:** [Armor Resistance](Armor%20Resistance.md)
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `armor_damage` in `tools/ballistics.py`

# Summary

Every hit on armor costs it durability points, whether the round penetrates or not. That matters because lower durability means lower resistance, so armor gets easier to penetrate with every hit it takes.

Three things set the wear:
- **The round's penetration**, which counts twice: high-penetration rounds wear armor much faster.
- **The ammo's `armorDamage` stat**, a percent.
- **The armor's material.** Aramid wears slowest, and ceramic and glass wear fastest.

A round that is stopped wears the armor a little more than one that goes through.

Two consequences shape every fight:
- **Each hit costs the same.** The wear doesn't depend on how worn the armor already is, so for one round durability falls in equal steps. Resistance then follows the curve on [Armor Resistance](Armor%20Resistance.md): slowly at first, then collapsing below 25% durability. A round's chance to penetrate jumps most on the hit where the resistance drops past its penetration.
- **Wear grows with penetration squared.** A round with 0.68 times the penetration wears armor only 0.46 times as fast, so a weak round both fails to penetrate and fails to wear the armor down.

> [!abstract] In one line
> Wear ≈ penetration × armorDamage% × material factor, with a minimum of 1 point per hit.

# Formula

> [!formula] Durability lost per hit
> $$\Delta\text{dur} = \max\left(1,\; P \cdot \frac{\text{armorDamage}}{100} \cdot k \cdot \text{destructibility}\right), \qquad k = \operatorname{clamp}\left(\frac{P}{10\cdot\text{class}},\, \text{lo},\, \text{hi}\right)$$
> - (lo, hi) = (0.6, 1.1) when the layer stops the round, and (0.5, 0.9) when it penetrates.
> - destructibility is the material's `destructibility` from the [tarkov.dev API](../Sources/tarkov.dev%20API.md).

> [!formula] Wear grows with penetration squared
> Whenever the clamp doesn't bite, $k = P / (10 \cdot \text{class})$, so
> $$\Delta\text{dur} = \frac{P^2}{10 \cdot \text{class}} \cdot \frac{\text{armorDamage}}{100} \cdot \text{destructibility}.$$
> $k$ uses the class, not the current resistance, so the wear per hit is the same on every hit by the same round.

> [!formula] Effective durability
> To compare armors made of different materials: effective durability = max durability ÷ destructibility. A 50-point aramid layer outlasts a 50-point ceramic plate.

# Worked example

> [!example] Illustrative class 4 plate, destructibility 0.5
> **Round with penetration 40, armorDamage 50%.** Then $k = 40/40 = 1.0$.
> - Stopped: $40 \times 0.5 \times 1.0 \times 0.5 = 10$ points.
> - Penetrated: $k$ caps at 0.9, so $40 \times 0.5 \times 0.9 \times 0.5 = 9$ points.
>
> **Round with penetration 25, same armorDamage.** Then $k = 25/40 = 0.625$, and a stop costs $25 \times 0.5 \times 0.625 \times 0.5 \approx 3.9$ points.
>
> The higher-penetration round wears the plate more than twice as fast, on top of being far more likely to penetrate it.

> [!example] M855A1 into a Granit 4, hit by hit
> M855A1: penetration 44, armor damage 47% (snapshot 2026-12-11, [Ammo](../Data/Ammo.md)). Granit 4: class 5, 50 points, ceramic (destructibility 0.6). $k = 44/50 = 0.88$, inside both clamps, so every hit costs $44 \times 0.47 \times 0.88 \times 0.6 = 10.92$ points, **21.8%** of the plate. Each row is the plate before that round.
>
> | Round | Durability | Resistance | Chance to penetrate |
> |---|---|---|---|
> | 1 | 100% | 50.3 | 30.3% |
> | 2 | 78.2% | 48.1 | 47.7% |
> | 3 | 56.3% | 44.6 | 82.5% |
> | 4 | 34.5% | 38.6 | 95.3% |
> | 5 | 12.6% | 24.9 | 100% |
>
> The chance jumps +17, **+35**, +13, +5. The biggest jump is from round 2 to 3, where the resistance passes from 4.1 above the round's penetration to 0.6 above it, across the steepest part of the curve ([Penetration Chance](Penetration%20Chance.md)). After that the curve is nearly flat, so the plate's collapse below 25% comes too late to matter for this round.
>
> **The same plate made of steel** (destructibility 0.525) loses 19.1% per hit, so the chance runs 30.3% → 44.9% → 71.1% → 93.5% → 96.9%: about half a round behind ceramic.

> [!example] Illustrative: a weaker round, penetration 30, same armor damage
> Against the same Granit 4, $k = 30/50 = 0.6$, so a hit costs $30 \times 0.47 \times 0.6 \times 0.6 = 5.08$ points, 10.2% of the plate. That is $5.08 / 10.92 = 0.465 = (30/44)^2$ of M855A1's wear.
>
> | Round | Durability | Resistance | Chance to penetrate |
> |---|---|---|---|
> | 1–5 | 100% → 59% | 50.3 → 45.2 | 0% |
> | 6 | 49.2% | 43.1 | 1.5% |
> | 7 | 39.1% | 40.2 | 9.2% |
> | 8 | 28.9% | 36.2 | 31.0% |
> | 9 | 18.8% | 30.2 | 87.4% |
> | 10 | 8.6% | 20.3 | 97.4% |
>
> M855A1 breaks this plate in 5 hits; this round needs 10, and does nothing at all for the first 5.

# Caveats

> [!warning] An estimate, not game code
> This formula is a regression fit to in-game test data, so read its results as estimates. One term is this wiki's reading of the source: its code computes (P ÷ class) × 10, which almost always hits the upper clamp, while its comments cite minima that only P ÷ (10 × class) can produce. The reasoning is in [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md).

> [!note] Two modeling choices
> - When a plate stops the round, the soft armor behind it loses no durability.
> - Gunsmith's engine subtracts the *expected* wear each hit. `kill_curve` instead simulates each hit's actual outcome, so in every trial durability follows its own path.
