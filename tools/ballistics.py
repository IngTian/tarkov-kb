"""Reference ballistics model for Escape from Tarkov.

Every formula here is documented, with its source and caveats, in wiki/concepts/.
This file only implements them, so agents compute the same way every time.
Standard library only. Run `python3 tools/ballistics.py` for the self-checks.

Units: durability percent is 0..100; blunt throughput and chances are fractions 0..1;
armor_damage_pct is the ammo's armorDamage stat (a percent, e.g. 50).
"""
import random
from dataclasses import dataclass, replace


def resistance(armor_class, dur_pct):
    """Armor resistance ("factor A"): about 10 x class at full durability, lower when damaged."""
    return (121 - 5000 / (45 + 2 * dur_pct)) * armor_class * 0.1


def pen_chance(pen, armor_class, dur_pct, guaranteed_margin=15):
    """Chance one round penetrates one armor layer.

    guaranteed_margin=15 applies the official 0.14.6.0 rule (pen >= resistance + 15 always
    penetrates). Pass None for TarkovGunsmith's curve, which tops out just under 99%.
    """
    if dur_pct <= 0:
        return 1.0
    a = resistance(armor_class, dur_pct)
    if guaranteed_margin is not None and pen >= a + guaranteed_margin:
        return 1.0
    if pen >= a:
        return (100 + pen / (0.9 * a - pen)) / 100
    if pen > a - 15:
        return 0.4 * (a - pen - 15) ** 2 / 100
    return 0.0


def reduction(pen, armor_class, dur_pct):
    """Multiplier on damage and penetration after a round penetrates a layer."""
    return min(max(pen / (resistance(armor_class, dur_pct) + 12), 0.6), 1.0)


def blunt_damage(damage, pen, armor_class, dur_pct, blunt_throughput):
    """Body damage when soft armor stops the round (plates deal none)."""
    k = min(max(1 - 0.03 * (resistance(armor_class, dur_pct) - pen), 0.2), 1.0)
    return blunt_throughput * k * damage


def armor_damage(pen, armor_damage_pct, armor_class, destructibility, penetrated):
    """Durability points a hit removes. A regression fit, not game code: treat as approximate.

    The pen/(10*class) term is our reading of TarkovGunsmith's intent; its code computes
    (pen/class)*10, which almost always clamps to the upper bound (see the source page).
    """
    lo, hi = (0.5, 0.9) if penetrated else (0.6, 1.1)
    k = min(max(pen / (10 * armor_class), lo), hi)
    return max(pen * armor_damage_pct / 100 * k * destructibility, 1.0)


@dataclass
class Layer:
    armor_class: int
    max_durability: float
    durability: float
    destructibility: float      # material.destructibility from the tarkov.dev API
    blunt_throughput: float = 0.0
    is_plate: bool = False


def hit(layers, damage, pen, armor_damage_pct, rng, frag_chance=0.0):
    """Resolve one hit through `layers` (outermost first). Mutates durability; returns body damage."""
    start_pen = pen
    for layer in layers:
        if layer.durability <= 0:
            continue
        d = 100 * layer.durability / layer.max_durability
        penetrated = rng.random() < pen_chance(pen, layer.armor_class, d)
        loss = armor_damage(pen, armor_damage_pct, layer.armor_class, layer.destructibility, penetrated)
        layer.durability = max(layer.durability - loss, 0.0)
        if not penetrated:
            return 0.0 if layer.is_plate else blunt_damage(damage, pen, layer.armor_class, d, layer.blunt_throughput)
        r = reduction(pen, layer.armor_class, d)
        damage, pen = damage * r, pen * r
    if start_pen >= 20 and rng.random() < frag_chance:
        damage *= 1.5
    return damage


def kill_curve(hp, layers, damage, pen, armor_damage_pct, frag_chance=0.0,
               max_hits=30, trials=20000, seed=0):
    """P(target dead by hit n), n = 1..max_hits, every hit on one vital zone with `hp` hit points.

    Monte Carlo: each trial copies the armor, so durability follows its own path.
    """
    rng = random.Random(seed)
    deaths = [0] * (max_hits + 1)
    for _ in range(trials):
        armor = [replace(layer) for layer in layers]
        left = hp
        for n in range(1, max_hits + 1):
            left -= hit(armor, damage, pen, armor_damage_pct, rng, frag_chance)
            if left <= 0:
                deaths[n] += 1
                break
    curve, total = [], 0
    for n in range(1, max_hits + 1):
        total += deaths[n]
        curve.append(total / trials)
    return curve


if __name__ == "__main__":
    assert abs(resistance(4, 100) - 40.24) < 0.01            # ~ class x 10 when intact
    a = resistance(4, 100)
    assert abs(pen_chance(a, 4, 100) - 0.9) < 1e-9           # both branches meet at 90%
    assert abs(pen_chance(a - 1e-9, 4, 100) - 0.9) < 1e-6
    assert pen_chance(a - 15, 4, 100) == 0.0
    assert pen_chance(a + 15, 4, 100) == 1.0
    assert 0.9 < pen_chance(a + 15, 4, 100, guaranteed_margin=None) < 0.99
    assert pen_chance(10, 6, 0) == 1.0
    assert reduction(100, 4, 100) == 1.0 and reduction(1, 4, 100) == 0.6
    assert armor_damage(1, 1, 6, 0.1, False) == 1.0          # minimum of 1 point per hit
    assert kill_curve(85, [], 50, 30, 50)[:3] == [0.0, 1.0, 1.0]   # bare thorax, 50 dmg: dead on hit 2
    wall = Layer(6, 1e9, 1e9, 0.5, is_plate=True)            # class 6 plate that never wears down
    assert kill_curve(85, [wall], 50, 10, 50, max_hits=5, trials=200)[-1] == 0.0
    print("ok")
