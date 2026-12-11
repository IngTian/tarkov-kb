> [!info]
> **Type:** Index · **Updated:** 2026-12-11 · **Game version:** 1.0
> **Tags:** #Type/Index

# What this is

An open knowledge base on Escape from Tarkov mechanics, starting with **ballistics**: what happens when a round hits armor, and how many hits it takes to kill. Each page explains one mechanic in plain words, gives the formula, works through an example with numbers, and says where the sources disagree. Two small Python modules implement all of it: `tools/ballistics.py` (the formulas) and `tools/combat.py` (shot-by-shot fights). AI agents can use it to answer loadout questions from live item stats.

> [!abstract] The short version
> 1. A round's chance to get through armor depends on its **penetration** compared with about **10 × the armor class**. 15 above that, it always gets through.
> 2. Every hit **wears the armor down**, making the next round more likely to get through.
> 3. Rounds that get through arrive **weakened**. Rounds stopped by a plate deal nothing, and rounds stopped by soft armor deal some blunt damage.
> 4. So against armor, **penetration usually beats damage**. [[Hits to Kill]] shows a low-damage round killing in 2 hits where a high-damage one needs 8.

# Reading order

**Start with [[Anatomy of a Hit]]**: one bullet from the trigger pull to the result, every step with numbers. The pages below go deeper into each step.

1. [[Penetration Chance]]: resistance, and the penetration curve.
2. [[Armor Durability Damage]]: how hits wear armor down.
3. [[Damage Through Armor]]: what reaches the body, plates over soft armor.
4. [[Body Hit Zones]]: health per part, hitboxes, fragmentation.
5. [[Hits to Kill]]: putting it together to compare ammo.

# All pages

| Page | What it covers |
|---|---|
| [[Anatomy of a Hit]] | **the main explainer**: one bullet, step by step, to armor and health |
| [[Penetration Chance]] | the chance a round penetrates one armor layer |
| [[Armor Durability Damage]] | durability points lost per hit |
| [[Damage Through Armor]] | weakened penetrating rounds, blunt damage, layer order |
| [[Body Hit Zones]] | HP per part, blacked-out limbs, hitbox thresholds, fragmentation |
| [[Hits to Kill]] | the kill curve, and how to compare loadouts |
| [[Ammo]] | every round's stats, by caliber, with the highest class it always penetrates |
| [[Armor Plates]] | every plate: class, durability, material, effective durability |
| [[Body Armor]] | every vest and armored rig: soft armor by zone, plate slots |
| [[Helmets]] | every helmet and face shield, per armored part, with ricochet parameters |
| [[BSG Patch 0.14.6.0]] | official notes: guaranteed penetration, the hitbox rework |
| [[eftarkov.com]] | the Chinese EFT wiki, used to cross-check the database |
| [[TarkovGunsmith Ballistics Engine]] | the community engine most formulas come from, and its disagreements |
| [[tarkov.dev API]] | where live ammo and armor stats come from |

# Coverage

> [!warning] Not covered yet
> - Penetration spread, and penetration and damage loss over distance. Both are confirmed to exist, but no formula has been published.
> - Ricochet's exact formula. [[Anatomy of a Hit]] models it from the data, but no source states it.
> - Blacked-out-limb multipliers other than legs, and HP for the stomach and arms (unverified).
> - Bleeds, buckshot, and fights where hits land on several zones.

Changes are recorded in [[Log]].
