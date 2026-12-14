> [!info]
> **Type:** Source (community code) · **Date:** 2026-11-19 (commit `0d298a1`) · **Read:** 2026-12-10
> **Tags:** #Type/Source #Topic/Ballistics
> **Where:** `BackEnd/WishGranter/Statics/Ballistics.cs` in https://github.com/Xerxes-17/TarkovGunsmith
> **Used by:** [Armor Resistance](../Mechanics/Armor%20Resistance.md), [Penetration Chance](../Mechanics/Penetration%20Chance.md), [Armor Durability Damage](../Mechanics/Armor%20Durability%20Damage.md), [Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md), [Body Hit Zones](../Mechanics/Body%20Hit%20Zones.md), [Hits to Kill](../Mechanics/Hits%20to%20Kill.md)

# Summary

The ballistics code behind the TarkovGunsmith calculator. It is the most complete public implementation of penetration, armor wear, blunt damage and hits to kill that this wiki found.

- **Licence:** the repository declares none. This wiki restates its formulas, which are facts about the game, and copies none of its code.
- **Provenance, per its own comments:** the penetration formulas come from a Desmos sheet (https://www.desmos.com/calculator/m8cmsfokkl). The armor-wear formulas were "gleaned from reverse regression analysis of a big data set of test results from in-game", so they are fits, not game code.

# What it implements

| Function | Computes | Page |
|---|---|---|
| `CalculateFactor_A`, `PenetrationChance` | resistance, and the chance to penetrate one layer | [Armor Resistance](../Mechanics/Armor%20Resistance.md), [Penetration Chance](../Mechanics/Penetration%20Chance.md) |
| `DamageToArmorBlock`, `DamageToArmorPenetration` | durability lost per hit | [Armor Durability Damage](../Mechanics/Armor%20Durability%20Damage.md) |
| `PenetrationDamage`, `CalculateReductionFactor`, `BluntDamage` | body damage after armor | [Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md) |
| `MultiLayerSimulation_EngineV2` | plate + soft armor, the HP distribution, kill chance per hit | [Hits to Kill](../Mechanics/Hits%20to%20Kill.md) |
| `GetLegMetaHTK` | leg shots to kill, fragmentation | [Body Hit Zones](../Mechanics/Body%20Hit%20Zones.md) |

It uses these health values: thorax 85, head 35, legs 65 each, and a pool of 375 once one leg is gone. A blacked-out leg passes on 0.7 of further damage (its comments say this used to be 1.0). Fragmentation applies only when penetration is at least 20, and multiplies damage by 1.5.

# Where it disagrees with other sources, or with itself

> [!warning] 1. No guaranteed penetration
> `PenetrationChance` never returns 1 while the armor has durability left; it approaches about 99%. The official 0.14.6.0 notes say penetration 15 or more above resistance always penetrates ([BSG Patch 0.14.6.0](BSG%20Patch%200.14.6.0.md)). This wiki follows the official rule.

> [!warning] 2. The armor-wear clamp
> Both wear functions clamp `bullet_penetration / armor_class * 10`. In C# that is (pen ÷ class) × 10, which is almost always above the clamp's maximum. The code's comments cite measured minima, such as 0.6 for 5.45 T against a class 5 Korund, and those are only reachable if the term is pen ÷ (10 × class). Inference: that is the intended term, and [Armor Durability Damage](../Mechanics/Armor%20Durability%20Damage.md) uses it.

> [!warning] 3. Plate blunt damage
> `MultiLayerSimulation_EngineV2` gives a plate block zero body damage ("plates seem to have 0 blunt damage"). The older `CalculateSingleShot` passes on 0.6 × the plate's blunt throughput when soft armor sits behind it. This wiki follows the newer V2 engine.

> [!warning] 4. Leg-meta precedence
> `GetLegMetaHTK` writes `ammo.Damage * 1 - frag_chance`, which computes damage − frag chance where damage × (1 − frag chance) is meant. The effect on the result is small.

> [!warning] 5. Hard-coded destructibility
> `GetDestructabilityFromMaterial` hard-codes a value per material. Checked against the live [tarkov.dev API](tarkov.dev%20API.md) data on 2026-12-11, seven of the eight match. The exception is ceramic: Gunsmith has 0.55, live data has 0.6. Use the live value.
