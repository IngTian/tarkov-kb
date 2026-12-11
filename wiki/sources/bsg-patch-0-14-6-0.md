---
type: source
tags: [official, patch-notes, penetration, hitboxes]
date: 2024-04-25
---

# Patch 0.14.6.0 notes (Battlestate Games)

Battlestate Games' official notes for patch 0.14.6.0. They reworked armor penetration and body-hitbox penetration, and they are the only official statement of the penetration rules this wiki relies on.

- **Where:** the official Russian post, https://vk.ru/@escapefromtarkov-patch-01460, under the headings "Переработка пробития брони" (armor penetration rework) and "Переработка пробития хитбоксов тела" (body hitbox penetration rework). English news summaries of the same patch include the Sportskeeda article "Escape From Tarkov update 0.14.6.0 (April 25)".
- **Read:** 2026-12-10. The translations below are this wiki's own.

## What it says

**Armor penetration:**
- If a round's penetration exceeds the armor's resistance by 15 or more, it always penetrates.
- Damaged armor's resistance falls as it loses durability points.
- Many rounds have a small random spread in their starting penetration. The API exposes it as `penetrationPowerDeviation`.
- Penetration falls as the bullet loses velocity, and can fall after the bullet hits armor, a body hitbox or an obstacle.

The English summaries add that intact armor's resistance is about its class × 10. That matches the resistance formula in [[penetration-chance]].

**Body hitboxes:**
- A body hitbox is always penetrated when the round's penetration exceeds the hitbox's threshold.
- The threshold is 20 for the head, forearm, upper arm, shin and thigh hitboxes.
- Passing through a body hitbox lowers the bullet's damage and penetration for the next hitbox. The loss depends mostly on the round's penetration, then on its caliber and the hitbox threshold: more penetration and a larger caliber mean less loss.

## Pages that cite it

[[penetration-chance]], [[body-hit-zones]].
