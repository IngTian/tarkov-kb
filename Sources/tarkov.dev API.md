> [!info]
> **Type:** Source (data API) · **Read:** 2026-12-10
> **Tags:** #Type/Source #Topic/Data
> **Where:** `https://api.tarkov.dev/graphql`, with its schema in `schema-static.mjs` of https://github.com/the-hideout/tarkov-api (GPL-3.0)
> **Used by:** [[Hits to Kill]], [[Armor Durability Damage]], [[Damage Through Armor]], [[Body Hit Zones]]

# Summary

A free, community-run GraphQL API serving current item stats from the game. Send a POST with a JSON body `{"query": "..."}`; no key is needed. This wiki takes its numbers from here rather than copying them, because ammo and armor stats change with patches.

> [!warning] Not yet verified live
> On 2026-12-10 and 12-11 every query returned `GraphQL server unavailable. Try again later.` The field names below come from the schema file, and the example query has not yet been run against the live server.

# Fields that matter

| Type | Fields |
|---|---|
| `Ammo` | `damage`, `penetrationPower`, `penetrationPowerDeviation`, `armorDamage` (a percent), `fragmentationChance`, `ricochetChance`, `projectileCount`, `initialSpeed`, `caliber` |
| `ItemPropertiesArmor`, `ItemPropertiesChestRig`, `ItemPropertiesHelmet` | `class`, `durability`, `material { destructibility }`, `bluntThroughput`, `zones`, `armorType`, `armorSlots` |
| `ItemArmorSlotLocked` | built-in armor: `class`, `durability`, `material`, `bluntThroughput`, `zones` |
| `ItemArmorSlotOpen` | a plate slot: `zones`, `allowedPlates` |
| `HealthPart` | `bodyPart`, `max` |

- Both `ammo` and `items` take `gameMode` (PvP or PvE stats), `lang`, `limit` and `offset`.
- `items` filters by `type`. The armor-related types are `armor`, `armorPlate`, `helmet` and `rig`.
- Unverified: whether `bluntThroughput` is a fraction or a percent. Check one known item first.

# Example query

```graphql
{
  ammo(lang: en) {
    item { shortName }
    caliber damage penetrationPower armorDamage fragmentationChance projectileCount
  }
}
```
