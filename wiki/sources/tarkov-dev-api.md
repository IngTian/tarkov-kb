---
type: source
tags: [api, data, ammo, armor]
date: 2026-12-10
---

# tarkov.dev GraphQL API

A free, community-run GraphQL API serving current item stats from the game. This wiki takes its numbers from here rather than copying them, because ammo and armor stats change with patches.

- **Endpoint:** `https://api.tarkov.dev/graphql`, accepting POST with a JSON body `{"query": "..."}`. No key needed.
- **Schema:** `schema-static.mjs` in https://github.com/the-hideout/tarkov-api (GPL-3.0). Read 2026-12-10.
- **Status on 2026-12-10:** every query returned `GraphQL server unavailable. Try again later.` The field names below come from the schema file, and the example query has not yet been run against the live server.

## Fields the ballistics pages need

- **`Ammo`:** `damage`, `penetrationPower`, `penetrationPowerDeviation`, `armorDamage` (a percent), `fragmentationChance`, `ricochetChance`, `projectileCount` (buckshot), `initialSpeed`, `caliber`, `lightBleedModifier`, `heavyBleedModifier`.
- **Armor:**
  - Types: `ItemPropertiesArmor` (vests), `ItemPropertiesChestRig` (armored rigs), `ItemPropertiesHelmet`, `ItemPropertiesArmorAttachment`.
  - Fields: `class`, `durability`, `material { name destructibility explosionDestructibility }`, `bluntThroughput`, `zones`, `armorType`, `armorSlots`.
- **Plates:** an `armorSlots` entry is either `ItemArmorSlotLocked`, built-in armor with its own `class`, `durability`, `material`, `bluntThroughput` and `zones`, or `ItemArmorSlotOpen`, a plate slot listing its `allowedPlates`.
- **Health:** `HealthPart { bodyPart max }`.

Unverified: whether `bluntThroughput` comes as a fraction (0–1) or a percent. TarkovGunsmith divides it by 100 in one function and not in another ([[tarkov-gunsmith-ballistics]]). Check one known item before relying on it.

## Example query (not yet run)

```graphql
{
  ammo(lang: en) {
    item { shortName }
    caliber damage penetrationPower armorDamage fragmentationChance projectileCount
  }
}
```

Both `ammo` and `items` take `gameMode` (PvP or PvE stats) and `limit`/`offset`. `items` takes `type`, and the armor-related values of the `ItemType` enum are `armor`, `armorPlate`, `helmet` and `rig`. Armor goes through `items(type: armor)`, with `properties` resolved via `... on ItemPropertiesArmor { class durability bluntThroughput material { destructibility } armorSlots { ... } }`.
