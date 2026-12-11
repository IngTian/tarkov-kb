"""Shot-by-shot combat model: accuracy, ricochet, armor stacks per body zone, limb damage spreading, time to kill.

Every rule here is explained, with sources and caveats, in Mechanics/Anatomy of a Hit.md and
Mechanics/Time to Kill.md. Primitives come from ballistics.py. Standard library only.
Run `python3 tools/combat.py` for the self-checks.
"""
import csv
import json
import math
import pathlib
import random
import sys
from dataclasses import dataclass, field, replace

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ballistics import armor_damage, blunt_damage, pen_chance, reduction  # noqa: E402

DB = pathlib.Path(__file__).resolve().parent.parent / "db"
PARTS = ("head", "thorax", "stomach", "left_arm", "right_arm", "left_leg", "right_leg")
VITAL = ("head", "thorax")
PLAYER_HP = {"head": 35, "thorax": 85, "stomach": 70, "left_arm": 60, "right_arm": 60, "left_leg": 65, "right_leg": 65}
# Bot health per part (SPT database, CC BY-NC-SA 4.0, restated; Tagilla matches tarkov.dev's live data).
BOT_HP = {
    "tagilla": {"head": 100, "thorax": 320, "stomach": 260, "left_arm": 130, "right_arm": 130, "left_leg": 140, "right_leg": 140},
    "killa": {"head": 70, "thorax": 210, "stomach": 170, "left_arm": 100, "right_arm": 100, "left_leg": 120, "right_leg": 120},
    "pmc": dict(PLAYER_HP),
    "rogue": {"head": 35, "thorax": 180, "stomach": 130, "left_arm": 105, "right_arm": 105, "left_leg": 110, "right_leg": 110},
    "raider": {"head": 35, "thorax": 160, "stomach": 130, "left_arm": 100, "right_arm": 100, "left_leg": 110, "right_leg": 110},
}
# Share of damage to a blacked-out part that is passed on, spread evenly over the parts still alive.
# globals.json: HandsOverdamage 0.7, StomachOverdamage 1.5, LegsOverdamage 1.0, and every part's
# OverDamageReceivedMultiplier 0.7. Inference: the effective factor is the product (see Body Hit Zones).
RECEIVED = 0.7
OVER_DAMAGE = {"stomach": 1.5 * RECEIVED, "left_arm": 0.7 * RECEIVED, "right_arm": 0.7 * RECEIVED,
               "left_leg": 1.0 * RECEIVED, "right_leg": 1.0 * RECEIVED}


@dataclass
class Armor:
    """One armor piece (a plate, a soft-armor panel, a helmet part). Shared between the zones it covers."""
    name: str
    armor_class: int
    max_durability: float
    durability: float
    destructibility: float
    blunt_throughput: float = 0.0
    is_plate: bool = False
    ricochet: tuple = None  # (x, y, z), helmets and face shields only: plates carry these too, but sources say only helmets ricochet


@dataclass
class Zone:
    """A spot on one body part, with the armor stack over it (outermost first)."""
    part: str
    share: float          # fraction of this part's hits that land on this spot
    layers: list = field(default_factory=list)


@dataclass
class Ammo:
    name: str
    damage: float
    pen: float
    armor_damage_pct: float
    frag_chance: float = 0.0
    ricochet_chance: float = 0.0
    projectiles: int = 1


def load_ammo(name):
    """An Ammo from db/ammo.csv, matched by exact name, then by unique substring."""
    rows = list(csv.DictReader(open(DB / "ammo.csv")))
    hits = [r for r in rows if r["name"] == name] or [r for r in rows if name.lower() in r["name"].lower()]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} rounds match {name!r}: {[r['name'] for r in hits][:8]}")
    r = hits[0]
    return Ammo(r["name"], float(r["damage"]), float(r["penetration"]), float(r["armor_damage"]),
                float(r["frag_chance"]), float(r["ricochet_chance"]), int(r["projectiles"]))


def load_armor(name, slot=None):
    """An Armor from db/armor.json: a whole item (plates, shields) or one armored slot of it (soft panels, helmet parts)."""
    items = json.load(open(DB / "armor.json"))
    materials = {k: v["destructibility"] for k, v in json.load(open(DB / "materials.json")).items()}
    hits = [a for a in items if a["name"] == name] or [a for a in items if name.lower() in a["name"].lower()]
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} items match {name!r}: {[a['name'] for a in hits][:8]}")
    a = hits[0]
    src = a if slot is None else next(s for s in a["slots"] if (s["slot"] or "").lower() == slot.lower())
    ric = src.get("ricochet")
    return Armor(f'{a["name"]}{"" if slot is None else " / " + slot}', src["class"], src["durability"],
                 src["durability"], materials[src["material"]], src["blunt"] or 0.0, a["kind"] == "plate",
                 (ric["x"], ric["y"], ric["z"]) if ric and a["kind"] in ("helmet", "face_shield") else None)


def ricochet_chance(angle, ricochet, ammo_ricochet=None):
    """Chance a hit at `angle` degrees off the surface normal ricochets.

    Inference (see Anatomy of a Hit): 0 below z, rising linearly from x at z to y at 90 degrees.
    If ammo_ricochet is given, it multiplies the result (one community reading).
    """
    x, y, z = ricochet
    if angle < z:
        return 0.0
    p = x + (y - x) * (angle - z) / (90 - z)
    return p * ammo_ricochet if ammo_ricochet is not None else p


def sphere_angle(rng):
    """Impact angle for a hit at a uniformly random point of a sphere's silhouette: P(angle <= t) = sin^2 t."""
    return math.degrees(math.asin(math.sqrt(rng.random())))


@dataclass
class Target:
    hp: dict
    zones: list                      # Zones; each part's shares should sum to 1
    over_damage: dict = field(default_factory=lambda: dict(OVER_DAMAGE))
    max_hp: dict = None

    def __post_init__(self):
        self.max_hp = dict(self.hp)

    def copy(self):
        """Deep copy for one simulated fight: armor objects stay shared between zones that share them."""
        clones = {}
        zones = [Zone(z.part, z.share, [clones.setdefault(id(a), replace(a)) for a in z.layers]) for z in self.zones]
        return Target(dict(self.max_hp), zones, dict(self.over_damage))

    def dead(self):
        return any(self.hp[p] <= 0 for p in VITAL)

    def apply(self, part, damage):
        """Damage a part; damage beyond 0 on a non-vital part, or to a blacked-out one, spreads on."""
        if part in VITAL or self.hp[part] > 0:
            overflow = max(damage - self.hp[part], 0.0) if part not in VITAL else 0.0
            self.hp[part] = max(self.hp[part] - damage, 0.0)
            if overflow == 0:
                return
            damage = overflow
        alive = [p for p in PARTS if self.hp[p] > 0]
        if not alive:
            return
        each = damage * self.over_damage.get(part, 1.0) / len(alive)
        for p in alive:
            self.hp[p] = max(self.hp[p] - each, 0.0)


@dataclass
class Shooter:
    ammo: Ammo
    rpm: float                # rounds per minute actually fired (semi-auto: your trigger rate)
    accuracy: dict            # part -> P(a shot hits that part); the remainder misses
    first_shot_s: object = 0.0  # seconds before the first shot: a number, or a function of rng (bots' delays)
    forced_misses: int = 0    # opening shots that always miss (bots' deliberate "bad shots")
    mag_size: int = 0         # 0 = never reload
    reload_s: float = 0.0
    use_ammo_ricochet: bool = True

    def shot_time(self, n, rng_start):
        """Time of the n-th trigger pull (1-based), given the sampled start time."""
        reloads = (n - 1) // self.mag_size if self.mag_size else 0
        return rng_start + (n - 1) * 60 / self.rpm + reloads * self.reload_s


def shoot(target, shooter, rng, n=1):
    """Resolve the n-th trigger pull against `target` (mutated). Returns a short outcome label."""
    if n <= shooter.forced_misses:
        return "miss"
    a = shooter.ammo
    part = None
    for _ in range(a.projectiles):  # each buckshot pellet rolls its own hit and spot
        r, acc, part = rng.random(), 0.0, None
        for p, prob in shooter.accuracy.items():
            acc += prob
            if r < acc:
                part = p
                break
        if part is None:
            continue
        zs = [z for z in target.zones if z.part == part]
        z = rng.choices(zs, weights=[z.share for z in zs])[0] if zs else Zone(part, 1.0)
        damage, pen = a.damage, a.pen
        outer = z.layers[0] if z.layers else None
        if outer and outer.ricochet and outer.durability > 0:
            amr = a.ricochet_chance if shooter.use_ammo_ricochet else None
            if rng.random() < ricochet_chance(sphere_angle(rng), outer.ricochet, amr):
                continue  # deflected: no damage
        for layer in z.layers:
            if layer.durability <= 0:
                continue
            d = 100 * layer.durability / layer.max_durability
            penetrated = rng.random() < pen_chance(pen, layer.armor_class, d)
            layer.durability = max(layer.durability - armor_damage(pen, a.armor_damage_pct, layer.armor_class,
                                                                    layer.destructibility, penetrated), 0.0)
            if not penetrated:
                damage = 0.0 if layer.is_plate else blunt_damage(damage, pen, layer.armor_class, d,
                                                                 layer.blunt_throughput)
                break
            k = reduction(pen, layer.armor_class, d)
            damage, pen = damage * k, pen * k
        else:
            if a.pen >= 20 and rng.random() < a.frag_chance:
                damage *= 1.5
        target.apply(part, damage)
    return part or "miss"


def time_to_kill(target, shooter, trials=10000, max_shots=200, seed=0):
    """Monte Carlo: list of times (seconds) to kill, None where the target survived max_shots."""
    rng = random.Random(seed)
    return [_one_fight(target, shooter, rng, max_shots) for _ in range(trials)]


def _one_fight(target, shooter, rng, max_shots):
    start = shooter.first_shot_s(rng) if callable(shooter.first_shot_s) else shooter.first_shot_s
    t = target.copy()
    for n in range(1, max_shots + 1):
        shoot(t, shooter, rng, n)
        if t.dead():
            return shooter.shot_time(n, start)
    return None


def duel(us, our_gun, them, their_gun, trials=10000, max_shots=300, seed=0):
    """P(we kill them first), P(they kill us first), P(neither): independent fights, compared on time.

    us / them are Targets (our body and kit, theirs); our_gun shoots at them, their_gun at us.
    Inference: treats the two fights as independent (no flinch, no one stopping to heal or hide).
    """
    rng = random.Random(seed)
    win = lose = 0
    for _ in range(trials):
        a = _one_fight(them, our_gun, rng, max_shots)
        b = _one_fight(us, their_gun, rng, max_shots)
        if a is not None and (b is None or a < b):
            win += 1
        elif b is not None and (a is None or b < a):
            lose += 1
        elif a is not None:
            win, lose = win + 0.5, lose + 0.5  # same instant
    return {"win": win / trials, "lose": lose / trials, "neither": 1 - (win + lose) / trials}


def summarize(times):
    """Median, 10th and 90th percentile, and P(kill) of a time_to_kill result."""
    done = sorted(t for t in times if t is not None)
    q = lambda f: done[min(int(f * len(done)), len(done) - 1)] if done else None  # noqa: E731
    return {"p_kill": len(done) / len(times), "p10": q(0.1), "median": q(0.5), "p90": q(0.9)}


if __name__ == "__main__":
    rng = random.Random(1)
    # ricochet curve: 0 below z, x at z, y at 90
    assert ricochet_chance(60, (0.4, 0.9, 70)) == 0 and ricochet_chance(70, (0.4, 0.9, 70)) == 0.4
    assert abs(ricochet_chance(90, (0.4, 0.9, 70)) - 0.9) < 1e-12
    # sphere angles: P(angle > 70) = cos^2 70 ~ 0.117
    share = sum(sphere_angle(rng) > 70 for _ in range(200000)) / 200000
    assert abs(share - math.cos(math.radians(70)) ** 2) < 0.005
    # spreading: a blacked arm passes on 0.7 of damage, split over the 6 parts still alive
    t = Target(dict(PLAYER_HP), [])
    t.apply("left_arm", 60)
    assert t.hp["left_arm"] == 0
    t.apply("left_arm", 60)
    assert abs(t.hp["thorax"] - (85 - 60 * 0.49 / 6)) < 1e-9
    # unarmored thorax, 100 damage: one shot, at t = first_shot_s
    gun = Shooter(Ammo("test", 100, 30, 50), rpm=600, accuracy={"thorax": 1.0}, first_shot_s=0.25)
    assert summarize(time_to_kill(Target(dict(PLAYER_HP), []), gun, trials=50)) == \
        {"p_kill": 1.0, "p10": 0.25, "median": 0.25, "p90": 0.25}
    # forced misses, reloads: 1 forced miss, then one-shot kills; 10 rpm -> second pull at 6 s
    slow = Shooter(Ammo("test", 100, 30, 50), rpm=10, accuracy={"thorax": 1.0}, forced_misses=1)
    assert summarize(time_to_kill(Target(dict(PLAYER_HP), []), slow, trials=20))["median"] == 6.0
    assert Shooter(Ammo("t", 1, 1, 1), rpm=600, accuracy={}, mag_size=30, reload_s=3).shot_time(31, 0) == 6.0
    # duel: a guaranteed one-shot at 0.1 s beats one at 0.2 s
    fast = replace(gun, first_shot_s=0.1)
    assert duel(Target(dict(PLAYER_HP), []), replace(gun, first_shot_s=0.2), Target(dict(PLAYER_HP), []), fast,
                trials=20)["lose"] == 1.0
    # real data loads
    assert load_ammo("5.56x45mm M855A1").pen > 0 and load_armor("Altyn assault helmet (Olive Drab)", "Helmet_top").ricochet
    print("ok")
