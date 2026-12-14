> [!info]
> **Type:** How-to · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/HowTo #Topic/Loadout
> **Depends On:** [Penetration Chance](Penetration%20Chance.md), [Armor Durability Damage](Armor%20Durability%20Damage.md), [Damage Through Armor](Damage%20Through%20Armor.md)
> **Sources:** [tarkov.dev API](../Sources/tarkov.dev%20API.md) (ammo and plate stats, snapshot 2026-12-11), [SPT Database](../Sources/SPT%20Database.md) (bot gear, via [Bots](../Data/Bots.md))
> **Code:** `pen_chance`, `reduction`, `armor_damage` in `tools/ballistics.py`

# Summary

Penetration decides whether a round does anything to an armored target; damage decides how much once it does. So:

1. **Pick enough penetration to clear the highest armor class you expect.** Below the armor's resistance, every point of penetration matters a lot ([Penetration Chance](Penetration%20Chance.md)).
2. **Then take the most damage you can get at that penetration.** Above the resistance, extra penetration buys little.

What that means in practice:

- **Bosses and AI PMCs** wear class 4–6 plates and class 3–4 helmets. Use high-penetration rounds throughout. A low-penetration round mixed into the same magazine is close to a wasted shot against them, because it neither gets through nor wears the plate down much.
- **Scavs** wear little armor. A mid-penetration, high-damage round beats both extremes: it keeps almost all its damage through class 2 and still gets through class 3.
- **Don't mix rounds in one magazine.** A fixed rotation can't choose its target, so the weak rounds land on whatever you happen to be shooting. Load separate magazines by expected target instead. The cost is a magazine swap if the target changes mid-raid.
- **Tracers as an empty-magazine warning.** If you want tracers, put a few (3–5) at the end of the magazine rather than spreading them through it. They tell you the magazine is nearly empty, and they cost little when they hit a plate you've already worn down.

> [!abstract] In one line
> Choose penetration for the armor you expect, then maximize damage; separate magazines beat mixed ones.

# Formula

> [!formula] Expected damage per hit, one armored layer
> $$E = p(P;\ A) \cdot r(P, A) \cdot \text{damage}$$
> where $p$ is the chance to penetrate ([Penetration Chance](Penetration%20Chance.md)) and $r = \operatorname{clamp}\big(P / (A + 12),\ 0.6,\ 1\big)$ is the weakening ([Damage Through Armor](Damage%20Through%20Armor.md)). Both rise with penetration, so a round with less penetration has to make up for it with a lot more raw damage.

> [!formula] Wear scales with penetration squared
> Durability lost per hit is $P \cdot \frac{\text{armorDamage}}{100} \cdot k \cdot \text{destructibility}$ with $k = P / (10 \cdot \text{class})$, clamped ([Armor Durability Damage](Armor%20Durability%20Damage.md)). Unclamped, that is proportional to $P^2$: a round with 0.68 times the penetration wears a plate only $0.68^2 = 0.46$ times as fast.

# Worked example

All stats from the 2026-12-11 data snapshot ([Ammo](../Data/Ammo.md)): **M855A1** damage 49, penetration 44, armor damage 47%; **M856A1** 52, 38, 44%; **M855** 54, 31, 37%; **FMJ** 57, 23, 33%. Every armor layer is at full durability unless stated.

> [!example] A boss plate: M855A1 against M856A1 as M855A1 wears it down
> Every bullet hits the plate and M855A1 does the wear. Each row is the plate before that bullet.
>
> **Granit 4** (class 5, 50 points, ceramic): M855A1 costs it 21.8% per hit.
>
> | Bullet | Durability | Resistance | M855A1 | M856A1 |
> |---|---|---|---|---|
> | 1 | 100% | 50.3 | 30.3% | 2.9% |
> | 2 | 78.2% | 48.1 | 47.7% | 9.7% |
> | 3 | 56.3% | 44.6 | 82.5% | 27.9% |
> | 4 | 34.5% | 38.6 | 95.3% | 83.4% |
> | 5 | 12.6% | 24.9 | 100% | 97.6% |
>
> **Cult Termite**, Tagilla's usual front plate (class 6, 65 points, titanium): M855A1 costs it only 9.6% per hit, has no chance at all for the first 2 bullets, and first beats a coin flip on bullet 8 (74.1%). M856A1 is still at 0% on bullet 5.
>
> M856A1 never beats M855A1 on a plate: its chance is lower at every durability, it wears the plate about 30% less per hit, and its 3 extra damage is lost to the weakening (34.6 kept for M855A1 through a fresh class 5 plate, 31.7 for M856A1). It wins only on unarmored parts, 52 to 49.

> [!example] AI PMCs: mostly class 4 plates and class 3–4 helmets ([Bots](../Data/Bots.md))
> | Fresh armor | M855A1 | M856A1 | M855 |
> |---|---|---|---|
> | class 4 | 94.3%, 41.3 kept | 65.2%, 37.8 kept | 13.3%, 32.4 kept |
> | class 3 | 97.4%, 49.0 kept | 96.5%, 46.8 kept | 91.9%, 39.7 kept |
>
> A PMC has 35 head HP. Behind a class 4 helmet, M855 gets through 13% of the time and then deals only 32.4, too little to kill. In a 2 M855A1 : 1 M855 rotation, every third shot against a class 4 PMC is close to wasted. Against a class 5 plate M855 has no chance at all until the plate is below 64% durability.

> [!example] Scavs: expected damage per hit
> | Target | FMJ | M855 | M855A1 |
> |---|---|---|---|
> | unarmored | **57** | 54 | 49 |
> | class 2 armor or helmet | 38.9 | **50.9** | 49.0 |
> | class 3 armor | 8.4 | 36.5 | **47.7** |
>
> M855 is the scav round: 3 behind FMJ on bare targets, best against class 2, and still 92% through class 3, where FMJ drops to 25%. Both one-shot a 35 HP head under a class 2 helmet when they get through.

> [!example] Tracers: spread through the magazine, or only at the end
> **Spread through it**, as 1 M856A1 tracer in every 6 rounds, the tracer has to earn its slot by improving your aim. Expected damage per hit on a plated zone, against pure M855A1:
>
> | Target plate | 5:1 mix against pure M855A1 | Tracers must raise your hit rate by at least |
> |---|---|---|
> | fresh class 4 | −6.1% | 6.5% relative (40% → 42.6%) |
> | class 5 at 50% | −10.3% | 11.5% |
> | fresh class 5 | −15.2% | 17.9% |
>
> **Only at the end**, the cost depends on what the last rounds hit. On a plate already stripped by the M855A1 before them, almost nothing: against a broken Granit 4, M856A1 gets through 97.6–100% of the time, and expected damage through the class 3 soft armor behind is 45.2 against 47.7. On a new class 4 target late in the magazine, each tracer gets through 65% of the time instead of 94%. That second case is why 3–5 tracers beat 10: the warning only needs to be noticeable.
>
> Magazines fire the last round loaded first, so load the tracers first (player knowledge, not from a source page).

# Caveats

> [!warning] Scav gear is player experience, not data
> The scav example assumes mostly no helmet and at most class 2–3 armor, from player experience. The wiki has no scav loadout data yet ([Bots](../Data/Bots.md) covers bosses, AI PMCs, Rogues and Raiders).

> [!warning] Not included
> - **Ricochet** off helmets, which lowers every helmet number. How much may depend on the round's own ricochet stat; sources disagree ([Anatomy of a Hit](Anatomy%20of%20a%20Hit.md)).
> - **Blunt damage** when soft armor stops a round, which gives low-penetration rounds some damage back against class 3.
> - **Fragmentation**, **prices**, and the **time a magazine swap costs** in a fight.
- **How much tracers help your aim**, and whether they reveal your position to players or AI.
> - The per-bullet tables assume every bullet hits the plate; real fights spread hits over zones ([Hits to Kill](Hits%20to%20Kill.md)).

> [!note] Stats change with patches
> Recompute from the current [tarkov.dev API](../Sources/tarkov.dev%20API.md) data before relying on any number here, especially the share of PMCs wearing class 5, which the wiki doesn't have.
