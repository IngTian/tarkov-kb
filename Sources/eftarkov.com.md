> [!info]
> **Type:** Source (community wiki) · **Read:** 2026-12-11
> **Tags:** #Type/Source #Topic/Data
> **Where:** https://www.eftarkov.com/ (the Chinese EFT wiki), list pages such as `/ammo`, `/armor`, `/helmet`, and item pages `/item/<game id>`
> **Used by:** [Ammo](../Data/Ammo.md), [Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md)

# Summary

A Chinese-language Escape from Tarkov wiki with live item data. Its item pages use the game's own item ids, so its numbers can be matched one-to-one with the [tarkov.dev API](tarkov.dev%20API.md). This wiki uses it as an **independent cross-check** of the generated database, and for two things tarkov.dev doesn't show. Its `robots.txt` allows reading everything except `/api/`.

# What it says

> [!quote] Ammo stats agree exactly with tarkov.dev (checked 2026-12-11)
> 192 rounds appear in both eftarkov's `/ammo` table and the tarkov.dev cache. Penetration, damage and armor damage match on **all 192, with zero differences**. Only grenades and flashbangs, which [Ammo](../Data/Ammo.md) leaves out, and one novelty flare appear on just one side.

> [!quote] Its damage-after-armor formula
> Each ammo page shows the damage left after penetrating each armor class, computed as penetration ÷ (10 × class + 12.5) × damage. That is the same shape as [Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md), with 10 × class + 12.5 where this wiki uses resistance + 12 (10.06 × class + 12 for intact armor). The two differ by under 1% of damage.

> [!quote] Extras on item pages
> - Each armor piece's **effective durability** (durability ÷ destructibility). For example, the 6B13 custom back plate shows 45 and 86, which gives destructibility ≈ 0.52 for armored steel, matching tarkov.dev's 0.525.
> - A **damage-by-distance** table for each round. Its formula isn't stated, so this wiki doesn't use it yet.
