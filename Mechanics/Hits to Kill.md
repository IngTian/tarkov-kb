> [!info]
> **Type:** How-to · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/HowTo #Topic/Loadout
> **Depends On:** [Penetration Chance](Penetration%20Chance.md), [Armor Durability Damage](Armor%20Durability%20Damage.md), [Damage Through Armor](Damage%20Through%20Armor.md), [Body Hit Zones](Body%20Hit%20Zones.md)
> **Sources:** [TarkovGunsmith Ballistics Engine](../Sources/TarkovGunsmith%20Ballistics%20Engine.md), [tarkov.dev API](../Sources/tarkov.dev%20API.md)
> **Code:** `kill_curve` in `tools/ballistics.py`

# Summary

This page answers "which ammo against this armor?" and "what are my odds?". The method: fetch live stats, simulate thousands of hit series through the target's armor, and read off the **kill curve**, which gives the chance the target is dead after each hit.

The curve accounts for three things at once:
- Penetration chance falls with each layer and rises as the armor wears.
- Penetrating rounds lose damage, and stopped rounds deal blunt damage or none.
- Every hit wears the armor down.

> [!abstract] In one line
> Against armor, penetration usually beats damage. Compare kill curves, not damage numbers.

# Recipe

> [!formula] Steps
> 1. **Get live stats** from the [tarkov.dev API](../Sources/tarkov.dev%20API.md). For each candidate ammo: `damage`, `penetrationPower`, `armorDamage`, `fragmentationChance`. For the target's armor on the zone you aim at: each layer's class, durability, material destructibility, blunt throughput, and whether it is a plate. Use the right `gameMode`, and never use stats from memory.
> 2. **Build the layers** for that zone, outermost first: the plate if any, then the soft armor. Start at full durability unless you know the armor is worn.
> 3. **Run `kill_curve`** with the zone's HP: 85 for the thorax, 35 for the head. Element $n$ is P(dead by hit $n$).
> 4. **Compare** the median hits to kill (where the curve crosses 50%), the hits to reach 90%, and P(kill within $k$ hits).

```python
import sys; sys.path.insert(0, "tools")
from ballistics import Layer, kill_curve
plate = Layer(armor_class=4, max_durability=50, durability=50, destructibility=0.5, is_plate=True)
soft  = Layer(armor_class=2, max_durability=40, durability=40, destructibility=0.25, blunt_throughput=0.3)
curve = kill_curve(hp=85, layers=[plate, soft], damage=55, pen=40, armor_damage_pct=50)
```

# Worked example

> [!example] Illustrative: three rounds against a class 4 plate over class 2 soft armor, thorax hits
> The armor and rounds are made up to show the method; they are not real items. Every round has armorDamage 50%. P(dead by hit $n$):
>
> | Round | Hit 2 | Hit 3 | Hit 6 | Hit 7 | Hit 8 | Hit 9 | Median hits | Hits for 90% |
> |---|---|---|---|---|---|---|---|---|
> | C: penetration 50, damage 45 | 93% | 100% | 100% | 100% | 100% | 100% | 2 | 2 |
> | A: penetration 40, damage 55 | 0% | 92% | 100% | 100% | 100% | 100% | 3 | 3 |
> | B: penetration 30, damage 60 | 0% | 0% | 1% | 11% | 64% | 98% | 8 | 9 |
>
> Round B has the most damage and is the worst by far. At penetration 30 against resistance 40.2 it usually bounces off the plate. A bounced round deals no damage, so B kills only after its stopped hits have worn the plate down. Round C has the least damage and kills in 2 hits: it gets through the plate 96% of the time, loses almost nothing doing so, and two of its hits total 86 > 85.

# From hits to winning a fight

> [!note] Inference: this wiki's model, not a source
> A fight also depends on how quickly and how accurately each side lands hits.
> - **Time to kill.** With fire rate $R$ (rounds per minute) and hit rate $h$, the $n$-th hit lands after about $\frac{n-1}{h} \cdot \frac{60}{R}$ seconds. Combine that with the kill curve to get a distribution of time to kill, then compare yours with the opponent's.
> - **Mixed hits.** Real fire spreads over zones. Track HP per zone with a hit probability per zone. `kill_curve` assumes every hit lands on one vital zone.
>
> State every assumption in an answer: hit rate, zone mix, distance and starting durability. The ammo ranking is often robust to them, but the win probability isn't.

# Caveats

> [!warning] Not modeled
> - Penetration spread, and penetration and damage loss over distance.
> - Ricochet and impact angle, and face shields.
> - Bleeds and skills.
>
> Armor wear is a regression fit. Use results to compare options rather than as exact probabilities.
