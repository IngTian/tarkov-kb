"""Build the ammo and armor database from tarkov.dev's public data cache.

Writes machine-readable files to db/ and readable tables to Data/.
Usage: python3 tools/build_data.py   (stdlib only; needs network)

Source: https://json.tarkov.dev/regular/items and items_en (the cache behind tarkov.dev).
"""
import csv
import datetime
import json
import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ballistics import resistance  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://json.tarkov.dev/regular/"


def fetch(name):
    req = urllib.request.Request(BASE + name, headers={"User-Agent": "tarkov-kb data builder"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def guaranteed_class(pen):
    """Highest armor class an intact layer of which this round always penetrates (pen >= A + 15)."""
    best = 0
    for c in range(1, 7):
        if pen >= resistance(c, 100) + 15:
            best = c
    return best or "-"


def caliber_label(cal, ammo):
    """Readable caliber name: the words every round of this caliber shares, e.g. '.45 ACP'."""
    names = [a["name"] for a in ammo if a["caliber"] == cal]
    words = names[0].split()
    common = []
    for i, w in enumerate(words):
        if all(len(n.split()) > i and n.split()[i] == w for n in names) and len(names) > 1:
            common.append(w)
        else:
            break
    return {"762x35": ".300 Blackout"}.get(cal) or " ".join(common) or cal


def cell(v):
    return str(v).replace("|", "/")


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(cell(v) for v in row) + " |" for row in rows]
    return "\n".join(out)


def pct(x):
    return f"{round(100 * x)}%" if x else "-"


def ricochet(p):
    x, y, z = p.get("ricochetX"), p.get("ricochetY"), p.get("ricochetZ")
    return {"x": x, "y": y, "z": z} if x is not None else None


def main():
    raw = fetch("items")
    en = fetch("items_en")["data"]
    items, materials = raw["data"]["items"], raw["data"]["armorMaterials"]
    t = lambda k: en.get(k, k)  # noqa: E731
    today = datetime.date.today().isoformat()
    destr = {k: v["destructibility"] for k, v in materials.items()}

    ammo, armor = [], []
    for it in items.values():
        p = it.get("properties") or {}
        kind = p.get("propertiesType")
        if kind == "ItemPropertiesAmmo" and p.get("ammoType") in ("bullet", "buckshot"):
            ammo.append({
                "id": it["id"], "name": t(it["name"]), "short_name": t(it["shortName"]),
                "caliber": p["caliber"].removeprefix("Caliber"), "damage": p["damage"],
                "penetration": p["penetrationPower"], "pen_deviation": p.get("penetrationPowerDeviation"),
                "armor_damage": p["armorDamage"], "frag_chance": p["fragmentationChance"],
                "ricochet_chance": p["ricochetChance"], "projectiles": p.get("projectileCount") or 1,
                "speed": p.get("initialSpeed"), "light_bleed": p.get("lightBleedModifier"),
                "heavy_bleed": p.get("heavyBleedModifier"), "tracer": p.get("tracer"),
            })
            continue
        if kind not in ("ItemPropertiesArmor", "ItemPropertiesChestRig", "ItemPropertiesHelmet",
                        "ItemPropertiesArmorAttachment"):
            continue
        slots = []
        for s in p.get("armorSlots") or []:
            slots.append({
                "slot": s.get("nameId"), "class": s.get("class"), "durability": s.get("durability"),
                "material": s.get("armorMaterial"), "blunt": s.get("bluntThroughput"),
                "zones": [t(z) for z in s.get("zones") or []], "ricochet": ricochet(s),
                "allowed_plates": s.get("allowedPlates"),
            })
        if kind == "ItemPropertiesChestRig" and not slots and not p.get("class"):
            continue  # unarmored rig
        types = set(it.get("types") or [])
        kind_name = {"ItemPropertiesArmor": "vest", "ItemPropertiesChestRig": "rig",
                     "ItemPropertiesHelmet": "helmet"}.get(kind)
        if kind == "ItemPropertiesArmorAttachment":
            kind_name = "plate" if "armorPlate" in types else "face_shield" if "glasses" in types else "attachment"
        armor.append({
            "id": it["id"], "name": t(it["name"]), "short_name": t(it["shortName"]), "kind": kind_name,
            "class": p.get("class"), "durability": p.get("durability"), "material": p.get("material"),
            "blunt": p.get("bluntThroughput"), "zones": [t(z) for z in p.get("zones") or []],
            "ricochet": ricochet(p), "armor_type": t(p.get("armorType") or ""), "slots": slots,
        })

    ammo.sort(key=lambda a: (a["caliber"], -a["penetration"]))
    armor.sort(key=lambda a: (a["kind"], -(a["class"] or 0), a["name"]))
    names = {a["id"]: a["name"] for a in armor}

    (ROOT / "db").mkdir(exist_ok=True)
    with open(ROOT / "db/ammo.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ammo[0]))
        w.writeheader()
        w.writerows(ammo)
    (ROOT / "db/armor.json").write_text(json.dumps(armor, indent=1, ensure_ascii=False))
    (ROOT / "db/materials.json").write_text(json.dumps(materials, indent=1))
    (ROOT / "db/SNAPSHOT.txt").write_text(f"fetched {today} from {BASE}items and {BASE}items_en\n")

    header = lambda title, kind, body: (  # noqa: E731
        f"> [!info]\n> **Type:** Data · **Snapshot:** {today} · **Game version:** 1.3.5 (live, PvP)\n"
        f"> **Tags:** #Type/Data #Topic/{kind}\n"
        f"> **Source:** [tarkov.dev API](../Sources/tarkov.dev%20API.md) cache, generated by `tools/build_data.py`; do not edit by hand.\n\n"
        f"# {title}\n\n{body}\n")

    # Ammo page
    parts = []
    for cal in sorted({a["caliber"] for a in ammo}, key=lambda c: caliber_label(c, ammo)):
        rows = [[a["name"], a["damage"] if a["projectiles"] == 1 else f'{a["damage"]} × {a["projectiles"]}',
                 a["penetration"], f'{a["armor_damage"]}%', pct(a["frag_chance"]), pct(a["ricochet_chance"]),
                 a["speed"] and round(a["speed"]), guaranteed_class(a["penetration"])]
                for a in ammo if a["caliber"] == cal]
        parts.append(f"## {caliber_label(cal, ammo)}\n\n" + table(
            ["Round", "Damage", "Penetration", "Armor damage", "Frag", "Ricochet", "Speed (m/s)",
             "Always pens class"], rows))
    intro = ("Every round in the game, grouped by caliber, highest penetration first. "
             "**Always pens class** is the highest armor class that this round penetrates every time while "
             "the armor is intact (penetration ≥ resistance + 15; see [Penetration Chance](../Mechanics/Penetration%20Chance.md)). "
             "Damaged armor is easier. Buckshot damage is per pellet.\n\n")
    (ROOT / "Data").mkdir(exist_ok=True)
    (ROOT / "Data/Ammo.md").write_text(header("Ammo", "Ammo", intro + "\n\n".join(parts)))

    # Plates page
    plates = [a for a in armor if a["kind"] == "plate"]
    rows = [[a["name"], a["class"], a["durability"], a["material"],
             round(a["durability"] / destr[a["material"]]) if a["material"] in destr else "-",
             pct(a["blunt"]), ", ".join(a["zones"])] for a in plates]
    body = ("Every hard plate. **Effective durability** = durability ÷ material destructibility, so plates of "
            "different materials can be compared ([Armor Durability Damage](../Mechanics/Armor%20Durability%20Damage.md)). Blunt throughput is listed for "
            "completeness; per [Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md) a plate that stops a round passes no damage.\n\n"
            + table(["Plate", "Class", "Durability", "Material", "Effective durability", "Blunt", "Zone"], rows))
    (ROOT / "Data/Armor Plates.md").write_text(header("Armor Plates", "Armor", body))

    # Body armor page (vests and armored rigs)
    sections = []
    for a in [a for a in armor if a["kind"] in ("vest", "rig")]:
        soft = [s for s in a["slots"] if s["class"]]
        plate_slots = [s for s in a["slots"] if s["allowed_plates"]]
        lines = [f"### {a['name']}", f"*{'Armored rig' if a['kind'] == 'rig' else 'Body armor'} · "
                 f"{a['armor_type'] or '-'} · max class {a['class']}*", ""]
        if soft:
            lines.append(table(["Soft armor", "Class", "Durability", "Material", "Blunt", "Covers"],
                               [[s["slot"], s["class"], s["durability"], s["material"], pct(s["blunt"]),
                                 ", ".join(s["zones"])] for s in soft]))
        if plate_slots:
            lines += ["", table(["Plate slot", "Covers", "Accepts"],
                                [[s["slot"], ", ".join(s["zones"]),
                                  "; ".join(names.get(i, i) for i in s["allowed_plates"])] for s in plate_slots])]
        sections.append("\n".join(lines))
    body = ("Every vest and armored rig: its built-in soft armor by zone, and the plates each slot accepts "
            "(see [Armor Plates](Armor%20Plates.md)). A hit on a plated zone meets the plate first, then the soft armor "
            "behind it ([Damage Through Armor](../Mechanics/Damage%20Through%20Armor.md)).\n\n" + "\n\n".join(sections))
    (ROOT / "Data/Body Armor.md").write_text(header("Body Armor", "Armor", body))

    # Helmets and face shields
    def ric(r):
        return f'{r["x"]} / {r["y"]} / {r["z"]}°' if r else "-"
    rows = []
    for a in [a for a in armor if a["kind"] in ("helmet", "face_shield")]:
        parts_ = [s for s in a["slots"] if s["class"]] or [{"class": a["class"], "durability": a["durability"],
                  "material": a["material"], "blunt": a["blunt"], "zones": a["zones"], "ricochet": a["ricochet"],
                  "slot": a["kind"]}]
        for s in parts_:
            rows.append([a["name"], s["slot"], s["class"], s["durability"], s["material"], pct(s["blunt"]),
                         ", ".join(s["zones"]), ric(s["ricochet"])])
    body = ("Every helmet and face shield, one row per armored part. **Ricochet x / y / z** are the game's "
            "ricochet parameters; how they combine is covered in [Anatomy of a Hit](../Mechanics/Anatomy%20of%20a%20Hit.md).\n\n"
            + table(["Item", "Part", "Class", "Durability", "Material", "Blunt", "Covers", "Ricochet x / y / z"], rows))
    (ROOT / "Data/Helmets.md").write_text(header("Helmets", "Armor", body))

    print(f"{len(ammo)} rounds, {len(plates)} plates, "
          f"{sum(a['kind'] in ('vest', 'rig') for a in armor)} vests/rigs, "
          f"{sum(a['kind'] in ('helmet', 'face_shield') for a in armor)} helmets/shields")


if __name__ == "__main__":
    main()
