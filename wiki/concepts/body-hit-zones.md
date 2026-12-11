---
type: concept
tags: [health, hitboxes, fragmentation]
updated: 2026-12-10
---

# Body hit zones

A character's health is split across body parts. Losing all of the head or the thorax kills outright, and other parts pass damage on once they are blacked out (at 0 HP). Hitboxes also have their own penetration thresholds.

## Health per part

| Part | HP | Source |
|---|---|---|
| Head | 35 | Gunsmith |
| Thorax | 85 | Gunsmith |
| Stomach | 70 | unverified |
| Each arm | 60 | unverified |
| Each leg | 65 | Gunsmith |
| Total | 440 | Inference: Gunsmith's pool of 375 with one leg gone is 440 − 65 |

Unverified means the value comes from general player knowledge, not a source page. The API's `HealthPart { bodyPart max }` ([[tarkov-dev-api]]) settles it once the API is back up.

## Damage to a blacked-out limb

Damage to a part already at 0 HP is passed on to the rest of the body, multiplied by a factor. For legs the factor is 0.7. Gunsmith's comments say it used to be 1.0 ([[tarkov-gunsmith-ballistics]], `GetLegMetaHTK`). The factors for arms and stomach aren't in any source here yet.

## Hitbox penetration (official, 0.14.6.0)

- A body hitbox is always penetrated when the round's penetration exceeds its threshold. The threshold is 20 for the head, forearm, upper arm, shin and thigh ([[bsg-patch-0-14-6-0]]).
- A round that passes through a hitbox loses damage and penetration for the next one. The loss shrinks with higher penetration and larger caliber. No public formula exists.

## Fragmentation

Gunsmith applies fragmentation only when the round's penetration is at least 20. A fragment multiplies the hit's damage by 1.5, with the ammo's `fragmentationChance` as the probability ([[tarkov-gunsmith-ballistics]], `GetLegMetaHTK`). `hit` in `tools/ballistics.py` applies it to the damage that reaches the body. That is an assumption: Gunsmith only uses fragmentation in its leg calculation.

## Sources

- [[bsg-patch-0-14-6-0]]
- [[tarkov-gunsmith-ballistics]]
- [[tarkov-dev-api]]
