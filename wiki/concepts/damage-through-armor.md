---
type: concept
tags: [damage, armor, blunt-damage, plates]
updated: 2026-12-10
---

# Damage through armor

What reaches the body when a round hits armor. A penetrating round arrives weakened, and a stopped round deals blunt damage through soft armor but nothing through a plate. Implemented as `reduction`, `blunt_damage` and `hit` in `tools/ballistics.py`.

## When the round penetrates

Damage and penetration are both multiplied by

$$r = \operatorname{clamp}\left(\frac{P}{A + 12},\; 0.6,\; 1\right)$$

where A is the layer's resistance at its current durability ([[penetration-chance]]). A round needs P ≥ A + 12 to pass through at full strength, and loses at most 40% of each. The reduced penetration is what the next layer sees. Source: [[tarkov-gunsmith-ballistics]] (`PenetrationDamage`, `CalculateReductionFactor`). The official notes confirm that penetration can fall after hitting armor, without giving a formula ([[bsg-patch-0-14-6-0]]).

## When the round is stopped

- **Plate:** no body damage. Gunsmith's newer engine treats it this way and comments that "plates seem to have 0 blunt damage". An older Gunsmith function disagrees; see [[tarkov-gunsmith-ballistics]] § disagreements.
- **Soft armor (and helmets):**

$$\text{blunt} = \text{bluntThroughput} \cdot \operatorname{clamp}\big(1 - 0.03\,(A - P),\; 0.2,\; 1\big) \cdot \text{damage}$$

  The closer the round came to penetrating, the more blunt damage gets through. Throughput is the item's `bluntThroughput` from [[tarkov-dev-api]]. Check whether it comes as a fraction or a percent before using it.

## Layer order

Since 0.14, a vest or rig can carry hard plates over soft armor on some zones. A hit on a plated zone goes:

1. **Plate.** If the plate stops the round, no body damage, and the soft layer is untouched.
2. **Soft armor**, hit by the reduced round. If it stops the round, blunt damage only.
3. **Body**, hit by the round reduced again.

Which zones carry which layers depends on the item: its `zones` and `armorSlots` in [[tarkov-dev-api]]. Zones have changed between patches, so read them from the API, never from memory.

## Sources

- [[tarkov-gunsmith-ballistics]]
- [[bsg-patch-0-14-6-0]]
- [[tarkov-dev-api]]
