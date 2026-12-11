---
type: concept
tags: [armor, durability]
updated: 2026-12-10
---

# Armor durability damage

How many durability points one hit takes off an armor layer. Durability matters because resistance, and so the [[penetration-chance]] of every later round, falls as durability falls. Implemented as `armor_damage` in `tools/ballistics.py`.

## Formula

$$\Delta\text{dur} = \max\left(1,\; P \cdot \frac{\text{armorDamage}}{100} \cdot k \cdot \text{destructibility}\right), \qquad k = \operatorname{clamp}\left(\frac{P}{10\cdot\text{class}},\, \text{lo},\, \text{hi}\right)$$

- P is the round's penetration, and armorDamage is the ammo's `armorDamage` stat, a percent.
- destructibility is the material's `destructibility` from [[tarkov-dev-api]]. Materials range from aramid (wears slowest) to ceramic and glass (wear fastest).
- The clamp bounds are (lo, hi) = (0.6, 1.1) when the layer stops the round and (0.5, 0.9) when the round penetrates.
- Every hit costs at least 1 point.

So a stopped round wears armor more than one that goes through. High-penetration rounds wear armor more, since P appears twice, and ammo with a high armorDamage stat wears it faster still.

**How far to trust it.** This is a regression fit to in-game test data ([[tarkov-gunsmith-ballistics]]), not the game's code. Read the results as estimates. The P ÷ (10 × class) term is this wiki's reading of the source's intent: the source code as written computes (P ÷ class) × 10, which almost always hits the upper clamp. The reasoning is in that source page's § disagreements.

## Effective durability

To compare materials, effective durability = max durability ÷ destructibility (Gunsmith `GetEffectiveDurability`). A 50-point aramid layer lasts longer than a 50-point ceramic plate.

## Two simplifications to know about

- Gunsmith's hits-to-kill engine subtracts the *expected* durability loss on every hit, weighting the blocked and penetrated cases by the penetration chance. That is a mean-field shortcut. `kill_curve` in `tools/ballistics.py` instead simulates each hit's actual outcome, so durability follows its own path in every trial.
- When a plate stops the round, the soft armor behind it takes no durability damage (Gunsmith `MultiLayerSimulation_EngineV2`).

## Sources

- [[tarkov-gunsmith-ballistics]]
- [[tarkov-dev-api]]
