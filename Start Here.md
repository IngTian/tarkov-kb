> [!info]
> **Type:** Index · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Index

# What this is

An open knowledge base on Escape from Tarkov mechanics, starting with **ballistics**: what happens when a round hits armor, and how many hits it takes to kill. Each page explains one mechanic in plain words, gives the formula, works through an example with numbers, and says where the sources disagree. Two small Python modules implement all of it: `tools/ballistics.py` (the formulas) and `tools/combat.py` (shot-by-shot fights). AI agents can use it to answer loadout questions from live item stats.

> [!abstract] The short version
> 1. A round's chance to get through armor depends on its **penetration** compared with about **10 × the armor class**. 15 above that, it always gets through.
> 2. Every hit **wears the armor down**, making the next round more likely to get through.
> 3. Rounds that get through arrive **weakened**. Rounds stopped by a plate deal nothing, and rounds stopped by soft armor deal some blunt damage.
> 4. So against armor, **penetration usually beats damage**. [Hits to Kill](Mechanics/Hits%20to%20Kill.md) shows a low-damage round killing in 2 hits where a high-damage one needs 8.
> 5. **Bots** are slow to start but deadly once aimed: they need time to see you and to aim, and they throw some deliberate misses. Then a boss up close barely misses ([How Bots Shoot](Mechanics/How%20Bots%20Shoot.md)). [Time to Kill](Mechanics/Time%20to%20Kill.md) puts your clock against theirs.

# Reading order

**Start with [Anatomy of a Hit](Mechanics/Anatomy%20of%20a%20Hit.md)**: one bullet from the trigger pull to the result, every step with numbers. Then [How Bots Shoot](Mechanics/How%20Bots%20Shoot.md) for the other side of a fight, and [Time to Kill](Mechanics/Time%20to%20Kill.md) for both together. The pages below go deeper into each step.

1. [Armor Resistance](Mechanics/Armor%20Resistance.md): what a layer resists, by class and durability.
2. [Penetration Chance](Mechanics/Penetration%20Chance.md): the penetration curve, one layer and plate over soft armor.
3. [Armor Durability Damage](Mechanics/Armor%20Durability%20Damage.md): how hits wear armor down.
4. [Damage Through Armor](Mechanics/Damage%20Through%20Armor.md): what reaches the body, plates over soft armor.
5. [Body Hit Zones](Mechanics/Body%20Hit%20Zones.md): health per part, hitboxes, fragmentation.
6. [Hits to Kill](Mechanics/Hits%20to%20Kill.md): putting it together to compare ammo.
7. [Choosing Ammo](Mechanics/Choosing%20Ammo.md): the practical rule, by target.

# All pages

| Page | What it covers |
|---|---|
| [Anatomy of a Hit](Mechanics/Anatomy%20of%20a%20Hit.md) | **the main explainer**: one bullet, step by step, to armor and health |
| [How Bots Shoot](Mechanics/How%20Bots%20Shoot.md) | how bosses and AI see, aim (the shrinking ball), miss on purpose and fire |
| [Time to Kill](Mechanics/Time%20to%20Kill.md) | your time to kill, the bot's, and the chance you win; Tagilla as the example |
| [Armor Resistance](Mechanics/Armor%20Resistance.md) | resistance by armor class and durability, and where it collapses |
| [Penetration Chance](Mechanics/Penetration%20Chance.md) | the chance a round penetrates one layer, and plate plus soft armor |
| [Ricochet](Mechanics/Ricochet.md) | when helmets deflect a round: the angle, the curve, and how rare it is |
| [Armor Durability Damage](Mechanics/Armor%20Durability%20Damage.md) | durability points lost per hit |
| [Damage Through Armor](Mechanics/Damage%20Through%20Armor.md) | weakened penetrating rounds, blunt damage, layer order |
| [Body Hit Zones](Mechanics/Body%20Hit%20Zones.md) | HP per part, blacked-out limbs, hitbox thresholds, fragmentation |
| [Hits to Kill](Mechanics/Hits%20to%20Kill.md) | the kill curve, and how to compare loadouts |
| [Choosing Ammo](Mechanics/Choosing%20Ammo.md) | which round for bosses, AI PMCs and scavs, and why not to mix rounds in a magazine |
| [Stash Layout](Mechanics/Stash%20Layout.md) | where to keep items: the stash as a knapsack, a greedy rule and its bound |
| [Ammo](Data/Ammo.md) | every round's stats, by caliber, with the highest class it always penetrates |
| [Armor Plates](Data/Armor%20Plates.md) | every plate: class, durability, material, effective durability |
| [Body Armor](Data/Body%20Armor.md) | every vest and armored rig: soft armor by zone, plate slots |
| [Helmets](Data/Helmets.md) | every helmet and face shield, per armored part, with ricochet parameters |
| [Bots](Data/Bots.md) | boss and AI health per part, weapons, ammo and armor |
| [BSG Patch 0.14.6.0](Sources/BSG%20Patch%200.14.6.0.md) | official notes: guaranteed penetration, the hitbox rework |
| [eftarkov.com](Sources/eftarkov.com.md) | the Chinese EFT wiki, used to cross-check the database |
| [TarkovGunsmith Ballistics Engine](Sources/TarkovGunsmith%20Ballistics%20Engine.md) | the community engine most formulas come from, and its disagreements |
| [tarkov.dev API](Sources/tarkov.dev%20API.md) | where live ammo and armor stats come from |
| [SPT Database](Sources/SPT%20Database.md) | the game's own data: health, bot settings, loadouts (1.3.5) |
| [Bot AI Code](Sources/Bot%20AI%20Code.md) | how the client turns bot settings into shots |

# Coverage

> [!warning] Not covered yet
> - Penetration spread, and penetration and damage loss over distance. Both are confirmed to exist, but no formula has been published.
> - Ricochet's exact formula. [Anatomy of a Hit](Mechanics/Anatomy%20of%20a%20Hit.md) models it from the data, but no source states it.
> - How bots' aim time depends on distance and angle, and body hitbox sizes: both unpublished, so a bot's hit rate is a setting, not a derived number.
> - How the two damage-spreading factors for blacked-out parts combine (read as a product).
> - Bleeds, buckshot, and fights where hits land on several zones.

Changes are recorded in [Log](Log.md).
