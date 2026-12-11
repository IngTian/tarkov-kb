---
type: source
tags: [community, calculator, penetration, armor-damage, blunt-damage]
date: 2026-11-19
---

# TarkovGunsmith ballistics engine

The ballistics code behind the TarkovGunsmith calculator (tarkovgunsmith.com). It is the most complete public implementation of penetration, armor damage, blunt damage and hits-to-kill that this wiki found.

- **Where:** `BackEnd/WishGranter/Statics/Ballistics.cs` in https://github.com/Xerxes-17/TarkovGunsmith. Read at commit `0d298a119962e46a621c15d0c156d36a596b74dd` (2026-11-19).
- **Licence:** the repository declares none. This wiki restates its formulas, which are facts about the game, and copies none of its code.
- **Provenance, per its own comments:** the penetration formulas come from a Desmos sheet (https://www.desmos.com/calculator/m8cmsfokkl). The armor-damage formulas were "gleaned from reverse regression analysis of a big data set of test results from in-game", so they are fits, not game code.

## What it implements

| Function | What it computes | Wiki page |
|---|---|---|
| `CalculateFactor_A` | armor resistance from class and durability % | [[penetration-chance]] |
| `PenetrationChance` | chance to penetrate one layer | [[penetration-chance]] |
| `DamageToArmorBlock`, `DamageToArmorPenetration`, `GetDestructabilityFromMaterial` | durability lost per hit | [[armor-durability-damage]] |
| `PenetrationDamage`, `CalculateReductionFactor`, `BluntDamage` | body damage after armor | [[damage-through-armor]] |
| `MultiLayerSimulation_EngineV2`, `NightShade_CalculateNextHpProbabilities_MultiLayer` | plate + soft armor, HP distribution, chance to kill per hit | [[damage-through-armor]], [[hits-to-kill]] |
| `GetLegMetaHTK` | leg shots to kill, fragmentation | [[body-hit-zones]] |

## Where it disagrees with other sources, or with itself

1. **No 100% penetration.** `PenetrationChance` never returns 1 while the armor has durability left. It approaches about 99% as penetration grows. The official 0.14.6.0 notes say penetration 15 or more above resistance always penetrates ([[bsg-patch-0-14-6-0]]). This wiki follows the official rule.
2. **The armor-damage clamp.** Both armor-damage functions clamp `bullet_penetration / armor_class * 10`. In C# that is (pen ÷ class) × 10, which is almost always above the clamp's maximum. The code's comments cite measured minima, such as 0.6 for 5.45 T against a class 5 Korund. Those minima are only reachable if the term is pen ÷ (10 × class). Inference: pen ÷ (10 × class) is the intended term, and [[armor-durability-damage]] uses it.
3. **Plate blunt damage.** `MultiLayerSimulation_EngineV2` treats a plate block as zero body damage, with the comment "plates seem to have 0 blunt damage". The older `CalculateSingleShot` instead gives plates 0.6 × their blunt throughput when soft armor sits behind them. The wiki follows the V2 engine, the newer of the two.
4. **Leg meta.** `GetLegMetaHTK` computes average damage as `ammo.Damage * 1 - frag_chance`. Operator precedence turns that into damage − frag chance, not damage × (1 − frag chance). The intent is clear from the next term, and the effect on the result is small.
5. **Destructibility table.** `GetDestructabilityFromMaterial` hard-codes values per material, for example aramid 0.1875 and ceramic 0.55. The tarkov.dev API serves the live value as `material.destructibility` ([[tarkov-dev-api]]). Use the API's value. Whether the two match is unchecked, because the API was down on 2026-12-10.

## Health values it uses

Thorax 85, head 35, legs 65 each, and a whole-body pool of 375 once one leg is gone. A blacked-out leg passes on 0.7 of further damage. Its comment notes this used to be 1.0. It applies fragmentation only when penetration is at least 20, and a fragment multiplies the damage by 1.5.
