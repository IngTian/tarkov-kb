> [!info]
> **Type:** Source (game data) · **Read:** 2026-12-11
> **Tags:** #Type/Source #Topic/AI #Topic/Health
> **Where:** https://github.com/sp-tarkov/server-csharp (commit `fe74b07`, game 0.16.9.40743), and its community fork https://github.com/SP-Tushonka/server-csharp, branch `5.0x-dev` (commit `4c7b375`, game 1.3.5.1.48982); files under `SPT_Data/database/` (`bots/types/*.json`, `bots/core.json`, `globals.json`, `locations/*/base.json`)
> **Used by:** [Bots](../Data/Bots.md), [How Bots Shoot](../Mechanics/How%20Bots%20Shoot.md), [Body Hit Zones](../Mechanics/Body%20Hit%20Zones.md), [Time to Kill](../Mechanics/Time%20to%20Kill.md)

# Summary

SPT (Single Player Tarkov) is an offline server for the game. Its database is dumped from the live game: every bot type's health, gear pools and AI settings, and the game's global settings. The original project targets game 0.16.9. A community fork regenerated its bot files on 2026-12-07 from the current version, 1.3.5, which matches live. Inference: it really is a fresh live dump.

- **Licence: CC BY-NC-SA 4.0**, not MIT. This wiki only restates individual numbers, which are facts about the game, with attribution. It copies none of the JSON files.
- Large files such as `templates/items.json` are stored with Git LFS on SPT's own servers, not GitHub, so this wiki takes item stats from the [tarkov.dev API](tarkov.dev%20API.md) instead.

# What it says

> [!quote] Health
> - The player's body parts (`globals.json`, `Health.ProfileHealthSettings.BodyPartsSettings`): head 35, chest 85, stomach 70, arms 60, legs 65. That's identical in 0.16.9 and 1.3.5.
> - Each bot type's health is in its `bots/types` file. For the bots listed on [Bots](../Data/Bots.md), it's the same in both versions.

> [!quote] Damage to blacked-out parts (`globals.json`)
> - Every part's `OverDamageReceivedMultiplier` is 0.7.
> - Separately, the config sets `HandsOverdamage` 0.7, `StomachOverdamage` 1.5 and `LegsOverdamage` 1.
> - No source says how the two combine. See [Body Hit Zones](../Mechanics/Body%20Hit%20Zones.md) for how this wiki reads them.

> [!quote] Bot AI settings
> - The `difficulty` blocks set aiming, scatter, shooting, vision and core values per bot type and level ([How Bots Shoot](../Mechanics/How%20Bots%20Shoot.md)).
> - Tagilla, Killa, AI PMCs, Rogues and Raiders have the same values at every difficulty level.
> - `globals.json` → `bot_presets` overrides some values for PMCs, Raiders and Rogues. Each map's `base.json` scales accuracy speed, scatter and sight per map.

> [!note] Versions
> In SPT's 0.16.9 data, PMCs are built from SPT's own near-uniform `usec.json` and `bear.json` pools, not the game's. The 1.3.5 fork carries the game's PMC pools, which vary by difficulty. [Bots](../Data/Bots.md) uses the 1.3.5 values.
