> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Depends On:** [Penetration Chance](Penetration%20Chance.md)
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `reduction`, `blunt_damage`, `hit` in `tools/ballistics.py`

# Summary

What reaches the body depends on whether the armor stopped the round:

- **It penetrated.** The round arrives weakened. Damage and penetration both drop, by up to 40%, and the less margin the round had over the armor, the more it loses. The next layer then faces the weakened round.
- **A plate stopped it.** No damage gets through.
- **Soft armor or a helmet stopped it.** Some blunt damage gets through, and more the closer the round came to penetrating. That covers three cases: a helmet stops it; the round beats a plate and the soft armor behind stops it (blunt damage from the already weakened round); or it hits a soft-only spot, such as the armpit, sides or collar, and is stopped there.

Since 0.14 many vests and rigs carry a hard **plate over soft armor**. A hit on a plated zone has to beat the plate and then the soft layer, and pays the weakening twice: on a fresh kit, M855A1 that beats both a class 5 plate and class 3 soft armor keeps only about half its damage.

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
>
> The middle factor is 1 once $P \ge A$, and it reaches its floor of 0.2 when the round is $26.7$ or more below the resistance ($1 - 0.03 \times 26.7 = 0.2$). So even a round far too weak to penetrate passes a fifth of the armor's throughput.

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

> [!example] M855A1 through a Granit 4 and class 3 soft armor, every hit penetrating
> M855A1: damage 49, penetration 44 (snapshot 2026-12-11). Plate: class 5, resistance 50.3 when new. Soft armor: class 3, resistance 30.2, kept new.
> - **After the plate:** $r_1 = 44 / (50.3 + 12) = 0.706$, so damage 34.6 and penetration 31.1.
> - **After the soft armor:** $r_2 = 31.1 / (30.2 + 12) = 0.737$, so **25.5 reaches the thorax**, 52% of the raw 49. The round arrives at the soft armor barely above its resistance, so it is cut a second time.
>
> Each hit wears the plate ([Armor Durability Damage](Armor%20Durability%20Damage.md)), so later penetrating hits keep more:
>
> | Penetrating hit | Plate | $r_1$ | $r_2$ | Damage | Running total |
> |---|---|---|---|---|---|
> | 1 | 100% | 0.706 | 0.737 | 25.5 | 25.5 |
> | 2 | 78% | 0.732 | 0.764 | 27.4 | 52.9 |
> | 3 | 56% | 0.777 | 0.810 | 30.8 | 83.8 |
> | 4 | 34% | 0.870 | 0.908 | 38.7 | 122.5 |
> | 5 | 13% | 1 | 1 | 49.0 | 171.5 |
>
> An 85 HP thorax (a player or AI PMC) needs 4 penetrating hits: three fall 1.2 short, unless one fragments.

> [!example] Tagilla's head, through his welding mask
> The mask ("Gorilla" 73% or "UBEY" 25%, [Bots](../Data/Bots.md)) is class 5 armored steel with 40 durability and blunt throughput 0.198; his head has 100 HP. When the fresh mask stops M855A1, the blunt factor is $1 - 0.03 \times (50.3 - 44) = 0.811$, so $0.811 \times 0.198 \times 49 = 7.9$ reaches the head.
>
> Head hits to kill from the front, simulated with `kill_curve` (blunt damage and fragmentation included, ricochet not):
>
> | Round | Fresh mask: chance, damage through | Wear per hit | Median head hits | Dead by the 4th |
> |---|---|---|---|---|
> | M995 | 93%, 35.7 | 38% | 3 | 100% |
> | M855A1 | 30%, 34.6 | 24% | 4 | 93% |
> | M856A1 | 3%, 31.7 | 17% | 6 | 5% |
> | M855 | 0%, 32.4 | 9% | 10 | 0% |
>
> Blunt damage matters here: without it, M855A1's chance of a kill by the 3rd head hit falls from 42% to 22%, and M855's median rises from 10 head hits to 11.

# Caveats

> [!warning] Sources disagree on plate blunt damage
> Gunsmith's newer engine gives a plate block zero body damage. An older Gunsmith function passes on 0.6 × the plate's blunt throughput when soft armor sits behind it. This wiki follows the newer engine.

> [!note] Units and zones
> - `bluntThroughput` is a fraction, for example 0.33 for most aramid soft armor. That's confirmed in the live data ([tarkov.dev API](../Sources/tarkov.dev%20API.md)).
> - Which zones carry which layers differs by item and has changed between patches. Read it from [Body Armor](../Data/Body%20Armor.md), which is generated from live data, never from memory.
