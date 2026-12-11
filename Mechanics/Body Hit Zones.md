> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-11 · **Game version:** 1.0
> **Tags:** #Type/Mechanic #Topic/Health
> **Sources:** [[BSG Patch 0.14.6.0]], [[TarkovGunsmith Ballistics Engine]], [[tarkov.dev API]]
> **Code:** `kill_curve` (`hp` argument), fragmentation in `hit`, in `tools/ballistics.py`

# Summary

Health is split across seven body parts. Losing all of the **head** or the **thorax** kills at once. Any other part, once blacked out (at 0 HP), passes further damage on to the rest of the body at a reduced rate. That is why leg shots kill slowly.

Since 0.14.6.0, limb and head hitboxes also have a penetration threshold of 20: a round above it always passes through, losing some damage and penetration on the way. Rounds with penetration of at least 20 can also **fragment**, which deals 50% more damage.

> [!abstract] In one line
> Aim for the thorax (85 HP) or the head (35 HP). Everything else kills slowly, through reduced pass-on damage spread over the rest of the body.

# Values

> [!formula] Health per part
> | Part | HP | Source |
> |---|---|---|
> | Head | 35 | Gunsmith |
> | Thorax | 85 | Gunsmith |
> | Stomach | 70 | unverified |
> | Each arm | 60 | unverified |
> | Each leg | 65 | Gunsmith |
> | Total | 440 | inferred: Gunsmith's pool of 375 with one leg gone, plus that leg's 65 |

> [!formula] Damage to a blacked-out limb
> A blacked-out leg passes on **0.7** of further damage. Gunsmith's comments say this used to be 1.0. The factors for arms and stomach aren't in any source here yet.

> [!formula] Fragmentation
> Only when the round's penetration is at least 20: with probability `fragmentationChance`, the hit deals 1.5 × damage.

> [!formula] Hitbox penetration (official, 0.14.6.0)
> - A body hitbox is always penetrated when the round's penetration exceeds its threshold. The threshold is **20** for the head, forearm, upper arm, shin and thigh.
> - Passing through a hitbox lowers the round's damage and penetration for the next one. The loss shrinks with more penetration and a larger caliber. No formula has been published.

# Worked example

> [!example] Illustrative: fragmentation's average effect
> A round with damage 60, penetration 25 and fragmentation chance 20% deals 60 on 80% of hits and 90 on 20%. On average that is $0.8 \times 60 + 0.2 \times 90 = 66$ per hit, 10% more than its listed damage.

# Caveats

> [!warning] Unverified values
> The stomach and arm HP come from general player knowledge, not a source page. The API's `HealthPart { bodyPart max }` settles them once it is back up.

> [!note] A modeling choice
> `hit` applies fragmentation to every hit that reaches the body. Gunsmith uses it only in its leg calculation.
