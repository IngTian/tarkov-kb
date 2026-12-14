> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-11 · **Game version:** 1.3.5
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

> [!abstract] In one line
> Wear ≈ penetration × armorDamage% × material factor, with a minimum of 1 point per hit.

# Formula

> [!formula] Durability lost per hit
> $$\Delta\text{dur} = \max\left(1,\; P \cdot \frac{\text{armorDamage}}{100} \cdot k \cdot \text{destructibility}\right), \qquad k = \operatorname{clamp}\left(\frac{P}{10\cdot\text{class}},\, \text{lo},\, \text{hi}\right)$$
> - (lo, hi) = (0.6, 1.1) when the layer stops the round, and (0.5, 0.9) when it penetrates.
> - destructibility is the material's `destructibility` from the [tarkov.dev API](../Sources/tarkov.dev%20API.md).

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

# Caveats

> [!warning] An estimate, not game code
> This formula is a regression fit to in-game test data, so read its results as estimates. One term is this wiki's reading of the source: its code computes (P ÷ class) × 10, which almost always hits the upper clamp, while its comments cite minima that only P ÷ (10 × class) can produce. The reasoning is in [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md).

> [!note] Two modeling choices
> - When a plate stops the round, the soft armor behind it loses no durability.
> - Gunsmith's engine subtracts the *expected* wear each hit. `kill_curve` instead simulates each hit's actual outcome, so in every trial durability follows its own path.
