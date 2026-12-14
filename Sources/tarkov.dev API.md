> [!info]
> **Type:** Source (data) · **Read:** 2026-12-11
> **Tags:** #Type/Source #Topic/Data
> **Where:** the data cache `https://json.tarkov.dev/regular/items` plus English names from `items_en`; the GraphQL API `https://api.tarkov.dev/graphql`; its schema in `schema-static.mjs` of https://github.com/the-hideout/tarkov-api (GPL-3.0)
> **Used by:** [Ammo](../Data/Ammo.md), [Armor Plates](../Data/Armor%20Plates.md), [Body Armor](../Data/Body%20Armor.md), [Helmets](../Data/Helmets.md), [Hits to Kill](../Mechanics/Hits%20to%20Kill.md)

# Summary

tarkov.dev is the community's main source of live item stats. It has two doors:
- **The data cache** (`json.tarkov.dev/regular/items`), which the tarkov.dev website itself loads. `tools/build_data.py` reads it to build the [Ammo](../Data/Ammo.md), [Armor Plates](../Data/Armor%20Plates.md), [Body Armor](../Data/Body%20Armor.md) and [Helmets](../Data/Helmets.md) tables. `regular` is the PvP game mode; `pve` also exists.
- **The GraphQL API** (`api.tarkov.dev/graphql`). On 2026-12-10 and 12-11 it returned `GraphQL server unavailable`, while the cache stayed up.

Item names in the cache are locale keys, such as `<id> Name`. The script resolves them through `items_en`, the same way the website does: its `api-request.mjs` fetches `<path>_<lang>`.

# What it provides

| Item kind (`propertiesType`) | Fields the models use |
|---|---|
| `ItemPropertiesAmmo` | `damage`, `penetrationPower`, `penetrationPowerDeviation`, `armorDamage` (a percent), `fragmentationChance`, `ricochetChance`, `projectileCount`, `initialSpeed`, `caliber` |
| `ItemPropertiesArmor`, `ItemPropertiesChestRig` | `class`, `durability`, `zones`, and `armorSlots`: built-in soft armor (its own `class`, `durability`, `armorMaterial`, `bluntThroughput`, `zones`) or plate slots (`allowedPlates`) |
| `ItemPropertiesArmorAttachment` | plates (type `armorPlate`) and face shields (type `glasses`): `class`, `durability`, `material`, `bluntThroughput`, `zones`, `ricochetX/Y/Z` |
| `ItemPropertiesHelmet` | per-part `armorSlots` with `class`, `durability`, `armorMaterial`, `bluntThroughput`, `zones`, `ricochetX/Y/Z` |
| `armorMaterials` (top level) | `destructibility` per material |

> [!note] Settled by the live data
> - **`bluntThroughput` is a fraction** (for example 0.2376), not a percent.
> - **Material destructibility as of 2026-12-11:** aramid 0.1875, UHMWPE 0.3375, combined 0.375, titan 0.4125, aluminium 0.45, armored steel 0.525, **ceramic 0.6**, glass 0.6. All match Gunsmith's hard-coded table except ceramic, which Gunsmith has at 0.55 ([TarkovGunsmith Ballistics Engine](TarkovGunsmith%20Ballistics%20Engine.md)).

> [!quote] Cross-checked
> Ammo stats match eftarkov.com exactly on all 192 rounds both sites list ([eftarkov.com](eftarkov.com.md)).
