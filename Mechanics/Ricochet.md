> [!info]
> **Type:** Mechanic · **Updated:** 2026-12-14 · **Game version:** 1.3.5
> **Tags:** #Type/Mechanic #Topic/Ballistics
> **Sources:** [tarkov.dev API](../Sources/tarkov.dev%20API.md) (the helmet numbers $x$, $y$, $z$); the formula is this wiki's inference
> **Code:** `ricochet_chance`, `sphere_angle` in `tools/combat.py`; figures from `tools/figures.py`

# Summary

Only helmets and face shields ricochet. They're curved, so where a bullet lands decides its angle: near the middle it hits head-on, near the edge it grazes. A grazing hit can glance off and do nothing.

The angle $\theta$ is measured from the line perpendicular to the surface: head-on is $0°$ and a full graze is $90°$. (Measured from the surface instead, head-on is $90°$; the two conventions describe the same physics.)

![ricochet angle](../assets/Mechanics/ricochet-angle.png)

Each armored helmet part carries three numbers in the game data:

- $z$, the **threshold angle**. Below it a hit never ricochets.
- $x$, the **chance at the threshold**. The chance jumps from 0 straight to $x$ at $z$.
- $y$, the **chance at a full graze**. Between $z$ and $90°$ the chance rises in a straight line from $x$ to $y$.

On a round helmet most hits are far from grazing, so ricochet is a small effect overall: a few percent of head hits for the helmets that deflect most, and almost none for the rest.

> [!abstract] In one line
> A helmet ricochets only the hits that graze it past its threshold angle, and on a round helmet that's a thin rim.

# Formula

> [!formula] Ricochet chance at angle $\theta$ (inference)
> $$P(\text{ricochet}) = \begin{cases} 0 & \theta < z \\ x + (y - x)\,\dfrac{\theta - z}{90 - z} & \theta \ge z \end{cases}$$
> optionally multiplied by the ammo's own ricochet chance (see Caveats).

> [!formula] How often hits are grazing enough
> For hits spread evenly over a round helmet's outline, a hit at distance $r$ from the center of a sphere of radius $R$ meets the surface at angle $\theta$ with $\sin\theta = r / R$, and the share of the outline within $r$ is $(r/R)^2$. So
> $$P(\theta \le t) = \sin^2 t, \qquad P(\theta \ge z) = \cos^2 z.$$

# Worked example

> [!example] Tagilla's welding mask ($x = 0.4$, $y = 0.9$, $z = 70°$, the same as an Altyn) against a Kiver-M ($x = 0.2$, $y = 0.7$, $z = 85°$)
> ![ricochet chance](../assets/Mechanics/ricochet-chance.png)
>
> | Angle $\theta$ | 60° | 70° | 75° | 80° | 85° | 90° |
> |---|---|---|---|---|---|---|
> | Welding mask | 0% | 40% | 52.5% | 65% | 77.5% | 90% |
>
> - Only $\cos^2 70° = 11.7\%$ of hits on the mask graze it enough to ricochet at all; for the Kiver-M, $\cos^2 85° = 0.76\%$.
> - Averaged over all hits, the mask ricochets **6.7%** of them with its own numbers alone, or **2.5%** if M855A1's 38% ricochet stat also multiplies in. The Kiver-M: 0.3% and 0.1%.

# Caveats

> [!warning] No public source states the formula
> The curve above is this wiki's reading of the game data: every one of the 112 helmets with ricochet numbers has $x < y$, which fits a chance that rises toward a full graze. Two community readings differ on the ammo's role. One says the helmet numbers alone set the chance; the other says they only mark where a ricochet can happen and the ammo's ricochet stat is the roll. `tools/combat.py` multiplies the two by default (`use_ammo_ricochet=True`).

> [!warning] A competing claim, source not yet located
> A player-reported reading says ricochets happen only between 43.5° and 75°, with zero chance outside that band, so neither a head-on hit nor a full graze would ricochet. It doesn't say which line the angles are measured from. From the perpendicular, that band is mid-angle to grazing; from the surface, it's 15°–46.5° from the perpendicular, a fairly head-on band. Until the source is found, this ranks as player lore and the model above stays the default.

> [!note] Plates carry these numbers too
> Plates have ricochet numbers in the data, but sources say only helmets ricochet, so the model ignores them. Their numbers run the other way: Cult Termite and Global Armor's steel plate both have $x = 0.8$, $y = 0.3$, $z = 80°$. If the helmet reading above is right, that would mean a chance that falls toward a full graze, which is one more reason to treat the meaning of $x$, $y$, $z$ as uncertain (inference).

> [!note] Also not modeled
> - The model treats every helmet as a sphere; real helmets and face shields are flatter in places, which changes how often hits graze.
> - It assumes a ricochet costs the helmet no durability. That is unverified.
