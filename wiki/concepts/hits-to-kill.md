---
type: concept
tags: [hits-to-kill, loadout, how-to]
updated: 2026-12-10
---

# Hits to kill and comparing loadouts

How to answer "which ammo should I run against this armor?" and "what are my odds?". You get live stats, run them through the model, and read off a kill curve. This is the page an agent follows for loadout questions.

## Recipe

1. **Get live stats** from [[tarkov-dev-api]]:
   - For each candidate ammo: `damage`, `penetrationPower`, `armorDamage` and `fragmentationChance`.
   - For the target's armor on the zone you're aiming at: each layer's class, durability, material destructibility, blunt throughput, and whether it's a plate.
   Use the right `gameMode`. Never use stats from memory.
2. **Build the layers** for that zone, outermost first: the plate if the zone has one, then the soft armor ([[damage-through-armor]]). Set the starting durability. Full durability is the default; a used vest is weaker, and it is worth asking.
3. **Run `kill_curve`** from `tools/ballistics.py` with the zone's HP: 85 for the thorax, 35 for the head ([[body-hit-zones]]). Each element is P(target dead by hit n).
4. **Read and compare.** Useful summaries:
   - the median hits to kill (the first n where the curve reaches 0.5);
   - P(kill within k hits), for a k that fits your engagement;
   - hits to reach 90%.
   Plot or tabulate several ammo types side by side.

```python
import sys; sys.path.insert(0, "tools")
from ballistics import Layer, kill_curve
plate = Layer(armor_class=4, max_durability=50, durability=50, destructibility=0.5, is_plate=True)
soft  = Layer(armor_class=2, max_durability=40, durability=40, destructibility=0.25, blunt_throughput=0.3)
curve = kill_curve(hp=85, layers=[plate, soft], damage=55, pen=40, armor_damage_pct=50)
```

The numbers in that snippet are illustrative, not real items.

## From hits to winning a fight

Inference, this wiki's model rather than a source. A duel also depends on how fast and how accurately each side lands hits. Two refinements:

- **Time to kill.** With fire rate R (rounds per minute) and hit rate h (the share of shots that land on the zone), the n-th hit lands after about (n − 1) ÷ h shots, which takes about (n − 1) ÷ h × 60 ÷ R seconds. Combine that with the kill curve to get a distribution of time to kill. Then compare yours and the opponent's: the one who finishes sooner usually wins.
- **Mixed hits.** Real fire spreads over zones. Treat each hit as landing on zone z with some probability and track HP per zone. That needs a richer simulation than `kill_curve`, which assumes every hit lands on one vital zone.

State every assumption in the answer: the hit rate, the zone mix, the distance and the starting durability. The ammo choice is often robust to them, but the win probability isn't.

## Limits of the model

Not modeled:
- penetration spread and penetration loss over distance ([[penetration-chance]]);
- ricochet and angle;
- headwear that a face shield or ricochet makes unhittable;
- bleeds;
- skills.

Armor wear is a regression fit ([[armor-durability-damage]]). Treat a result as a comparison between options more than as an exact probability.

## Sources

- [[tarkov-gunsmith-ballistics]] (the engine this method follows)
- [[tarkov-dev-api]]
