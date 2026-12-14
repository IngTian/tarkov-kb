> [!info]
> **Type:** How-to · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/HowTo #Topic/Loadout #Topic/AI
> **Depends On:** [Anatomy of a Hit](Anatomy%20of%20a%20Hit.md), [How Bots Shoot](How%20Bots%20Shoot.md), [Hits to Kill](Hits%20to%20Kill.md)
> **Sources:** [SPT Database](../Sources/SPT%20Database.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md), [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md)
> **Code:** `time_to_kill`, `duel` in `tools/combat.py`; every table here is reproduced by `python3 tools/example_tagilla.py`
> **Data:** [Ammo](../Data/Ammo.md), [Body Armor](../Data/Body%20Armor.md), [Bots](../Data/Bots.md)

# Summary

This page puts both sides of a fight on a clock. [Anatomy of a Hit](Anatomy%20of%20a%20Hit.md), repeated shot after shot with your accuracy and fire rate, gives the distribution of **your time to kill the bot**. [How Bots Shoot](How%20Bots%20Shoot.md) does the same in reverse: its delays, its aim and its gun give **the bot's time to kill you**. Comparing the two clocks gives **the chance you win**.

> [!abstract] In one line
> Against Tagilla in the open at close range, his shotgun usually kills in 1–2 seconds, while 5.56 needs 6–12 seconds at 40% accuracy. Your odds turn almost entirely on how often he actually hits you.

# Method

> [!formula] Three steps
> 1. **Your time to kill:** simulate your shots one by one (accuracy per body part, fire rate, magazine and reload, the ammo against the bot's armor) until the bot's head or thorax reaches 0. Repeat 10,000 times.
> 2. **The bot's time to kill:**
>    - start time: first-contact delay plus aim time;
>    - its deliberate misses;
>    - its hit rate per body part;
>    - its gun, magazine and reload, against your armor.
> 3. **The duel:** draw one fight from each side and see who finishes first. Repeat.
>
> $$P(\text{win}) = P(T_{\text{you}} < T_{\text{bot}})$$

> [!warning] What the duel assumes (inference)
> The two fights run independently: nobody flinches, hides, heals or retreats, and being hit doesn't spoil anyone's aim. Real fights break all of these, so read the result as "in an open stand-up exchange".

# Example: you against Tagilla

## Setup

> [!example] Tagilla, facing you
> - Health 1,220 (thorax 320, stomach 260, head 100).
> - His most common kit ([Bots](../Data/Bots.md)): Crye AVS with a **Cult Termite class 6 front plate** over class 3 soft armor, and a **class 5 welding mask**.
> - He fires a **Saiga-12K** at 450 rpm, with 10-round magazines and a 3 s reload, using his real ammo mix: slugs 52%, buckshot 23%, flechette 11%, others.
> - He starts shooting after his first-contact delay (80% chance of about 0.1 s) plus **0.5 s of aim**.
> - At 15 m he makes **1 deliberate miss**, then hits 90% of the time: thorax 65%, stomach 20%, arms 10%, head 5%.

> [!example] You
> - M4A1 at 800 rpm, 30-round magazines, 3 s reload, first shot at 0.3 s.
> - **40% of your shots hit.** Aiming center mass, hits split thorax 50%, stomach 20%, arms 15%, legs 10%, head 5%. Aiming low: legs 55%, stomach 25%, thorax 15%, arms 5%.
> - Your kit, from [Anatomy of a Hit](Anatomy%20of%20a%20Hit.md): a 6B13 M with a Granit 4 class 5 plate and an Ops-Core FAST MT helmet.
> - On both sides, 70% of thorax hits are assumed to land on the plate.

## Your time to kill Tagilla

| Your ammo | Aim | Median | 10th–90th percentile |
|---|---|---|---|
| M855 | center mass | 12.0 s (77 rounds) | 7.4–16.9 s |
| M855 | low | 6.8 s (49 rounds) | 6.0–11.0 s |
| M855A1 | center mass | 7.6 s | 6.2–11.9 s |
| M995 | center mass | 6.5 s | 2.3–10.8 s |
| M995 | low | 11.0 s | 7.0–12.2 s |

- **Why M855 struggles:** its penetration of 31 can't touch his class 6 plate or class 5 mask. The damage comes from his soft-armor spots, his bare stomach and limbs, and blacked-out parts passing damage on.
- **Where to aim depends on the ammo.** With M855, aim low. With M995 (penetration 53, enough for his mask), aim center: its fast kills are head and thorax hits.
- **The M855 numbers your question was about:** at 40% hits, the chance he's dead within 30 rounds is 0% aiming center and 2% aiming low. Within 60 rounds it's 18% and 85%.

## Tagilla's time to kill you

| His ammo | Median | 10th–90th percentile |
|---|---|---|
| Copper Sabot HP slug (206 / pen 14) | 1.8 s | 1.1–5.7 s |
| SuperFormance HP slug (220 / pen 5) | 5.3 s | 1.2–9.5 s |
| 8.5mm Magnum buckshot (8 × 50 / pen 2) | 1.0 s | 0.7–1.8 s |
| Flechette (8 × 25 / pen 31) | 1.0 s | 0.9–1.2 s |
| AP-20 slug (164 / pen 37) | 1.0 s | 0.7–1.4 s |

His slugs can't penetrate your plate. They kill anyway:
- **Blunt damage:** about 35 per slug wherever your class 3 soft armor stops one.
- **Bare arms:** a slug blacks out an arm and passes the excess on.
- **Your face:** your helmet doesn't cover it.

Changing his aim time from 0.2 s to 1.0 s moves the Copper Sabot median only from 1.5 s to 2.3 s.

## The duel

| Your ammo and aim | Your hit rate | His hit rate 90% | His hit rate 50% | His hit rate 30% |
|---|---|---|---|---|
| M855, aim low | 40% | 4% | 36% | 68% |
| M855, aim low | 60% | 22% | 57% | 82% |
| M995, center mass | 40% | 11% | 45% | 73% |
| M995, center mass | 60% | 34% | 67% | 84% |

The table shows P(you kill him first), with Tagilla on Copper Sabot slugs. Against his full ammo mix at a 90% hit rate: M855 low 5%, M855 center 1%, M995 center 10%.

> [!note] Reading the duel
> - **Tagilla's hit rate is the number that decides this fight,** and it's the one the game data can't pin down yet. The hitbox sizes and the aim-time curves are unknown ([How Bots Shoot](How%20Bots%20Shoot.md)). On the reading of his aim offsets there, he barely misses once aimed within 25 m, so 90% is the realistic end. That is why fighting him in the open up close is a losing trade.
> - **What moves the odds:** range (more deliberate misses, more scatter), cover (breaks his aim and his line of sight), better ammo, and hitting more of your shots.

# Caveats

> [!warning] Not modeled
> - Tagilla charging with his hammer, which he often does (103–125 damage per swing, 2.25 m reach).
> - Movement and cover, armor angles (side and back plates), bleeds, painkillers and healing.
> - Penetration falling off with distance, and the bot's full-auto recoil.
>
> The share of hits that land on a plate is assumed (70%), and so are both sides' hit rates and splits. Change them in `combat.py`; the duel table shows they matter more than anything else.
