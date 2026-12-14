> [!info]
> **Type:** Explainer · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Explainer #Topic/Ballistics
> **Depends On:** [Penetration Chance](Penetration%20Chance.md), [Armor Durability Damage](Armor%20Durability%20Damage.md), [Damage Through Armor](Damage%20Through%20Armor.md), [Body Hit Zones](Body%20Hit%20Zones.md)
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `shoot` in `tools/combat.py`

# Summary

This page follows one bullet from the trigger pull to its result: where it lands, whether it glances off, what the armor does to it, and what is left of the armor and of the person afterwards. Every later page, including [Time to Kill](Time%20to%20Kill.md), is this sequence repeated until someone dies.

> [!abstract] The sequence
> 1. **Does it hit, and where?** Set by your accuracy.
> 2. **What armor covers that spot?** Set by the target's kit.
> 3. **Does it ricochet?** Helmets and face shields only.
> 4. **Does it penetrate each layer?** A roll per layer.
> 5. **Armor wear.** Every layer it touches loses durability.
> 6. **Damage reaching the body.** Reduced, blunt, or nothing.
> 7. **Fragmentation.**
> 8. **Health.** The part takes the damage. A blacked-out part passes it on to the rest of the body.
> 9. **Death check.** Head or thorax at 0.

The running example: a **5.56x45mm M855A1** (damage 49, penetration 44, armor damage 47%, fragmentation 44%, ricochet 38%; from [Ammo](../Data/Ammo.md)) fired at a player wearing a **6B13 M (Killa Edition)** with a **Granit 4 front plate** ([Body Armor](../Data/Body%20Armor.md), [Armor Plates](../Data/Armor%20Plates.md)).

# 1. Does it hit, and where?

Your accuracy decides this, and it's personal. The model takes it as a list: the chance that one shot lands on each body part, with the rest missing. Aim, recoil, distance, movement and skill all fold into these numbers, so set them to match how you play.

> [!example] An illustrative profile for a mid-range fight, aiming center mass
> thorax 40%, stomach 15%, arms 10%, legs 10%, head 5%, miss 20%.

# 2. What armor covers that spot?

Armor covers **spots**, not whole parts. In the 6B13 M, the front plate covers the center of the chest. Built-in soft armor (class 3, aramid) covers the rest of the thorax front and back, the sides, the collar and the groin. Arms and legs are bare. A thorax hit from the front meets either **plate, then soft armor**, or **soft armor only**.

How often a hit lands on the plated spot is geometry that the game data doesn't give. The model takes it as a share per part.

> [!warning] An assumption you should set
> The examples assume that, from the front, 70% of thorax hits land on the plate and 30% on soft armor only. That share is a guess to replace once better data exists.

# 3. Does it ricochet?

Ricochet applies to **helmets and face shields**: a hit at a grazing angle can glance off and do nothing. Each armored helmet part has three numbers in the game data, $x$, $y$ and $z$ (see [Helmets](../Data/Helmets.md)). [Ricochet](Ricochet.md) has the angle diagram, the curve and a competing claim.

> [!formula] Ricochet chance (inference)
> With impact angle $\theta$ measured from the surface normal (0° is head-on, 90° is a full graze):
> $$P(\text{ricochet}) = \begin{cases} 0 & \theta < z \\ x + (y - x)\,\dfrac{\theta - z}{90 - z} & \theta \geq z \end{cases}$$
> optionally multiplied by the ammo's ricochet chance.

> [!formula] How often hits are grazing
> For hits spread evenly over a round helmet's outline, $P(\theta > z) = \cos^2 z$. A hit at distance $r$ from the center of a sphere of radius $R$ meets the surface at angle $\theta$ with $\sin\theta = r/R$, and the share of the outline within $r$ is $(r/R)^2$.

> [!example] An Altyn ($x = 0.4$, $y = 0.9$, $z = 70°$), hit by M855A1
> - Only $\cos^2 70° = 11.7\%$ of hits are grazing enough to ricochet at all.
> - Averaged over all head hits, the ricochet chance is **6.7%** with the helmet's numbers alone, or **2.5%** if the ammo's 38% also applies.
> - For a Kiver-M ($z = 85°$) the same averages are 0.3% and 0.1%. Helmets with a low $z$ are the ones that deflect.

> [!warning] Sources disagree on how ricochet works
> No public source states the formula. The data supports the curve above: every helmet has $x < y$, so the chance rises toward a full graze. Two community readings differ on the ammo's role. One says the helmet values alone set the chance. The other says the helmet values only mark the zone where a ricochet can happen, and the ammo's ricochet stat is the roll. The model multiplies the two by default (`use_ammo_ricochet=True`); turn that off for the first reading. Plates carry ricochet numbers in the data too, but sources say only helmets ricochet, so the model ignores them. The model also assumes a ricochet costs the helmet no durability, which is unverified.

# 4. Does it penetrate each layer?

Each layer gets its own roll against its **resistance**, which is about 10 × class when intact and lower when worn ([Armor Resistance](Armor%20Resistance.md), [Penetration Chance](Penetration%20Chance.md)).

> [!example] M855A1 into the plated spot
> - **Plate**, class 5, resistance 50.3. Penetration 44 is 6.3 below the resistance, so the chance is $0.4\,(50.3 - 44 - 15)^2 / 100 =$ **30%**.
> - **If the plate is beaten, the soft armor**, class 3, resistance 30.2. The bullet arrives with penetration 31.1 (step 6), just above the resistance, so the chance is **92%**.
>
> On a fresh kit, only about 28% of hits on the plate get all the way through.

# 5. Armor wear

Every layer the bullet touches loses durability, whether or not it stops it ([Armor Durability Damage](Armor%20Durability%20Damage.md)). Wear lowers resistance, so each hit makes the next one likelier to get through.

> [!example] What one hit costs
> - **Plate:** $44 \times 0.47 \times 0.88 \times 0.6 \approx$ **10.9 of its 50 points**. 0.6 is ceramic's destructibility in the live data.
> - **Soft armor, when the plate is beaten:** about **2.5 of its 48 points**.
>
> The plate wears fast. Over successive hits its penetration chance against M855A1 goes 30% → **48% → 82% → 95% → 100%**: durability 78%, 56%, 34%, 13%, and resistance 48.1, 44.6, 38.6, 24.9. After the fourth hit it no longer stops this round at all.

# 6. Damage reaching the body

> [!formula] Three outcomes per layer ([Damage Through Armor](Damage%20Through%20Armor.md))
> - **Penetrated:** damage and penetration × $\operatorname{clamp}(P / (A + 12),\ 0.6,\ 1)$. The bullet continues.
> - **Stopped by a plate:** no damage.
> - **Stopped by soft armor:** blunt damage of $\text{throughput} \times \operatorname{clamp}(1 - 0.03(A - P),\ 0.2,\ 1) \times \text{damage}$.

> [!example] M855A1 through the plate, then the soft armor
> - **The plate:** factor $44 / 62.3 = 0.71$, so the bullet comes out with damage 34.6 and penetration 31.1.
> - **The soft armor:** factor $31.1 / 42.2 = 0.74$, so **25.5 damage** reaches the thorax.
> - **If the soft armor stops it instead:** $0.33 \times 1 \times 34.6 =$ **11.4 blunt damage**.
> - **If the plate stops it:** nothing.

# 7. Fragmentation

A round with penetration of at least 20 that reaches the body fragments with its fragmentation chance, dealing 1.5 × damage ([Body Hit Zones](Body%20Hit%20Zones.md)). For M855A1 that's 44%: the 25.5 becomes 38.3 on those hits.

# 8. Health, and damage to blacked-out parts

The damage lands on the part that was hit. The body has seven parts with their own HP. When a part other than the head or thorax is at 0 (blacked out), damage to it, including any overflow past 0, **spreads evenly over all parts still alive**, multiplied by that part's factor.

> [!formula] Spreading from a blacked-out part
> $$\text{each living part loses}\ \frac{\text{damage} \times m_{\text{part}}}{\text{number of living parts}}$$

> [!example] A blacked-out arm hit for 60, six parts alive
> The effective factor for an arm is $m = 0.7 \times 0.7 = 0.49$, so each living part, the thorax and head included, loses $60 \times 0.49 / 6 = 4.9$.

> [!note] Where the factors come from
> The game's own settings give each part a source factor (arms 0.7, stomach 1.5, legs 1.0) and a received factor of 0.7 on every part. The effective factor is their product: arms 0.49, stomach 1.05, legs 0.70. That the two multiply is an inference, explained in [Body Hit Zones](Body%20Hit%20Zones.md).

# 9. Death check

The person dies when the **head or the thorax** reaches 0. Other parts at 0 don't kill on their own; they kill by spreading damage until the thorax or head runs out.

> [!example] Where the example ends after one thorax hit on the plated spot
> - **70%: the plate stops it.** The plate loses 10.9 durability; the player loses nothing.
> - **28%: it goes through both layers.** The thorax takes 25.5, or 38.3 if it fragments. The plate loses 10.9, the soft armor 2.5.
> - **2%: the plate is beaten but the soft armor stops it.** The thorax takes 11.4 blunt damage.

[Time to Kill](Time%20to%20Kill.md) repeats this until the head or thorax reaches 0.
