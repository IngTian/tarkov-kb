> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Depends On:** [Penetration Chance](Penetration%20Chance.md)
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `reduction`, `blunt_damage`, `hit` in `tools/ballistics.py`

# Summary

What reaches the body depends on whether the armor stopped the round:

- **It penetrated.** The round arrives weakened. Damage and penetration both drop, by up to 40%, and the less margin the round had over the armor, the more it loses. The next layer then faces the weakened round.
- **A plate stopped it.** No damage gets through.
- **Soft armor or a helmet stopped it.** Some blunt damage gets through, and more the closer the round came to penetrating.

Since 0.14 many vests and rigs carry a hard **plate over soft armor**. A hit on a plated zone has to beat the plate and then the soft layer.

> [!abstract] In one line
> A round with 12 or more penetration above a layer's resistance passes it at full strength. Below that it loses up to 40% of its damage and penetration at each layer.

# Formula

> [!formula] After penetrating a layer
> Damage and penetration are both multiplied by
> $$r = \operatorname{clamp}\left(\frac{P}{A + 12},\; 0.6,\; 1\right)$$
> where $A$ is the layer's resistance at its current durability ([Armor Resistance](Armor%20Resistance.md)).

> [!formula] Blunt damage when soft armor stops the round
> $$\text{blunt} = \text{bluntThroughput} \cdot \operatorname{clamp}\big(1 - 0.03\,(A - P),\; 0.2,\; 1\big) \cdot \text{damage}$$
> Plates pass on no blunt damage.

> [!formula] Layer order on a plated zone
> 1. **Plate.** If it stops the round, there's no body damage, and the soft layer is untouched.
> 2. **Soft armor**, hit by the reduced round. If it stops it, only blunt damage gets through.
> 3. **Body**, hit by the round as reduced again.

# Worked example

> [!example] Illustrative: a round with damage 55 and penetration 40, against a class 4 plate over class 2 soft armor
> **The plate**, class 4, at full durability, has resistance 40.2.
> - The chance to penetrate is 87%.
> - If it penetrates: $r = 40 / (40.2 + 12) = 0.766$, so the round comes out with damage 42.1 and penetration 30.6.
>
> **The soft armor**, class 2, at full durability, has resistance 20.1.
> - The chance to penetrate is 98%.
> - If it penetrates: $r = 30.6 / (20.1 + 12) = 0.954$, so **40.2 damage** reaches the thorax.
> - If it stops the round, with blunt throughput 0.3: $0.3 \times 1 \times 42.1 \approx$ **12.6 blunt damage**.
>
> Two hits through both layers deal about 80. That is short of the thorax's 85, so this round needs three hits.

# Caveats

> [!warning] Sources disagree on plate blunt damage
> Gunsmith's newer engine gives a plate block zero body damage. An older Gunsmith function passes on 0.6 × the plate's blunt throughput when soft armor sits behind it. This wiki follows the newer engine.

> [!note] Units and zones
> - `bluntThroughput` is a fraction, for example 0.33 for most aramid soft armor. That's confirmed in the live data ([tarkov.dev API](../Sources/tarkov.dev%20API.md)).
> - Which zones carry which layers differs by item and has changed between patches. Read it from [Body Armor](../Data/Body%20Armor.md), which is generated from live data, never from memory.
