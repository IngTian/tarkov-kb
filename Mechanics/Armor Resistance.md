> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md)
> **Code:** `resistance` in `tools/ballistics.py`; figures from `tools/figures.py`

# Summary

Every armor layer has a **resistance**, the number a bullet's penetration is compared against ([Penetration Chance](Penetration%20Chance.md)). Two things set it: the armor's class, and how much of its durability is left.

- **New armor** resists about 10 × its class: a new class 4 plate has resistance 40.2.
- **Destroyed armor** (0% durability) resists about 1 × its class, which is almost nothing.
- **In between, armor holds up well, then collapses.** At 50% durability it keeps 86% of its resistance, and at 25% it keeps 68%. Below 25% it falls off a cliff.

The class only scales the curve, so those shares are the same for every class. One consequence: a class 6 plate worn to 25% resists about as well as a new class 4 plate (41.0 against 40.2).

> [!abstract] In one line
> Armor keeps most of its resistance until about 25% durability, then loses it fast.

# Formula

> [!formula] Resistance
> With durability $d$ as a percent of the armor's maximum (0–100):
> $$A = \left(121 - \frac{5000}{45 + 2d}\right) \cdot \frac{\text{class}}{10}$$
> At $d = 100$ the bracket is $100.6$, so $A = 10.06 \times \text{class}$. At $d = 0$ it is $9.9$, so $A = 0.99 \times \text{class}$.

> [!formula] Share of resistance kept
> The class cancels:
> $$\frac{A(d)}{A(100)} = \frac{121 - \frac{5000}{45 + 2d}}{100.6}$$
> This is 94.8% at 75% durability, 86.0% at 50%, 68.0% at 25% and 9.8% at 0%, for every class.

> [!formula] How fast it drops
> $$\frac{dA}{dd} = \frac{10000}{(45 + 2d)^2} \cdot \frac{\text{class}}{10}$$
> As a share of new resistance, one point of durability is worth 0.17% at 100%, 0.47% at 50%, 1.1% at 25% and 4.9% near 0%. The curve is about 30 times steeper at the bottom than at the top.

# Worked example

> [!example] Resistance by class and durability
> ![armor resistance](../assets/Mechanics/armor-resistance.png)
>
> | Class | 0% | 25% | 50% | 75% | 100% |
> |---|---|---|---|---|---|
> | 1 | 1.0 | 6.8 | 8.7 | 9.5 | 10.1 |
> | 2 | 2.0 | 13.7 | 17.3 | 19.1 | 20.1 |
> | 3 | 3.0 | 20.5 | 26.0 | 28.6 | 30.2 |
> | 4 | 4.0 | 27.3 | 34.6 | 38.1 | 40.2 |
> | 5 | 4.9 | 34.2 | 43.3 | 47.7 | 50.3 |
> | 6 | 5.9 | 41.0 | 51.9 | 57.2 | 60.4 |
>
> Going from 100% to 50% durability costs a class 4 plate only 5.6 resistance. Going from 50% to 0% costs it 30.6.

# Caveats

> [!warning] A community formula
> The formula is TarkovGunsmith's `CalculateFactor_A`, reverse-engineered from the game. BSG's 0.14.6.0 notes say only that intact armor resists about 10 × class and that resistance falls as durability is lost. Both statements match the formula.

> [!note] Why these constants (inference)
> The constants land almost exactly on 10 × class at full durability and 1 × class at zero. That suggests they were tuned for those two endpoints, but BSG has never published the reasoning.

> [!note] Where durability comes from
> How much durability each hit removes is on [Armor Durability Damage](Armor%20Durability%20Damage.md). A plate at 0% durability is skipped entirely: every round passes it ([Penetration Chance](Penetration%20Chance.md)).
