> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Health
> **Sources:** [SPT Database](../Sources/SPT%20Database.md), [BSG Patch 0.14.6.0](../Sources/BSG%20Patch%200.14.6.0.md), [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `PLAYER_HP`, `BOT_HP`, `OVER_DAMAGE`, `Target.apply` in `tools/combat.py`
> **Data:** [Bots](../Data/Bots.md) (boss and AI health)

# Summary

Health is split across seven body parts. Losing all of the **head** or the **thorax** kills at once. Any other part, once blacked out (at 0 HP), passes further damage on to the rest of the body at a reduced rate. That is why leg shots kill slowly.

Since 0.14.6.0, limb and head hitboxes also have a penetration threshold of 20: a round above it always passes through, losing some damage and penetration on the way. Rounds with penetration of at least 20 can also **fragment**, which deals 50% more damage.

> [!abstract] In one line
> Aim for the thorax (85 HP) or the head (35 HP). Everything else kills slowly, through reduced pass-on damage spread over the rest of the body.

# Values

> [!formula] Health per part
> | Part | HP |
> |---|---|
> | Head | 35 |
> | Thorax | 85 |
> | Stomach | 70 |
> | Each arm | 60 |
> | Each leg | 65 |
> | Total | 440 |
>
> From the game's own settings (`globals.json` in the [SPT Database](../Sources/SPT%20Database.md)); Gunsmith agrees. Bosses and AI have far more: Tagilla has 1,220 ([Bots](../Data/Bots.md)).

> [!formula] Damage to a blacked-out part
> Damage to a part already at 0, and damage beyond what took it to 0, is spread evenly over every part still alive, multiplied by a factor $m$:
> $$\text{each living part loses } \frac{\text{damage} \times m}{\text{number of living parts}}$$
>
> | Part hit | Source factor | Received factor | Effective $m$ |
> |---|---|---|---|
> | Arm | 0.7 | 0.7 | **0.49** |
> | Stomach | 1.5 | 0.7 | **1.05** |
> | Leg | 1.0 | 0.7 | **0.70** |
>
> The game data has both columns (`HandsOverdamage` / `StomachOverdamage` / `LegsOverdamage`, and every part's `OverDamageReceivedMultiplier`). Inference: the effective factor is their product. That reading matches Gunsmith's 0.7 for legs, which its comments say used to be 1.0, and the patch note that cut this damage by 30%. Player guides list the source column alone.

> [!formula] Fragmentation
> Only when the round's penetration is at least 20: with probability `fragmentationChance`, the hit deals 1.5 × damage.

> [!formula] Hitbox penetration (official, 0.14.6.0)
> - A body hitbox is always penetrated when the round's penetration exceeds its threshold. The threshold is **20** for the head, forearm, upper arm, shin and thigh.
> - Passing through a hitbox lowers the round's damage and penetration for the next one. The loss shrinks with more penetration and a larger caliber. No formula has been published.

# Worked example

> [!example] Illustrative: fragmentation's average effect
> A round with damage 60, penetration 25 and fragmentation chance 20% deals 60 on 80% of hits and 90 on 20%. On average that is $0.8 \times 60 + 0.2 \times 90 = 66$ per hit, 10% more than its listed damage.

# Caveats

> [!warning] One inference left
> How the two damage-spreading factors combine isn't documented anywhere. The product is the reading that fits every other source. If it's wrong, the source column alone would make blacked-out parts pass on more damage (arms 0.7, stomach 1.5, legs 1.0).

> [!note] A modeling choice
> `hit` applies fragmentation to every hit that reaches the body. Gunsmith uses it only in its leg calculation.
