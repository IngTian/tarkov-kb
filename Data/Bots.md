> [!info]
> **Type:** Data · **Snapshot:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Data #Topic/AI
> **Source:** [SPT Database](../Sources/SPT%20Database.md) (1.3.5 fork, commit `4c7b375`), Tagilla also cross-checked against [tarkov.dev API](../Sources/tarkov.dev%20API.md). Maintained by hand: numbers restated, not copied files.

# Bots

Health and the most common gear for the bots the [Time to Kill](../Mechanics/Time%20to%20Kill.md) models use. Spawn shares are each item's weight divided by the total weight in its slot. How bots aim is on [How Bots Shoot](../Mechanics/How%20Bots%20Shoot.md).

# Health per body part

| Bot | Head | Thorax | Stomach | Each arm | Each leg | Total |
|---|---|---|---|---|---|---|
| Player / AI PMC | 35 | 85 | 70 | 60 | 65 | 440 |
| Tagilla | 100 | 320 | 260 | 130 | 140 | 1,220 |
| Killa | 70 | 210 | 170 | 100 | 120 | 890 |
| Rogue | 35 | 180 | 130 | 105 | 110 | 775 |
| Raider | 35 | 160 | 130 | 100 | 110 | 745 |

Tagilla's numbers match tarkov.dev's live data exactly.

# Tagilla

| Slot | Most common (share) |
|---|---|
| Weapon | Saiga-12K full-auto 49% (450 rpm); AKS-74UN 17% (650 rpm); RPK-16 11%; Saiga-12K ver.10 semi-auto 10%; MP-155 9%; AA-12 3% |
| Melee | Dead Blow Hammer, 100%: 103 slash and 125 stab damage, reach 2.25 m |
| 12 ga ammo | Copper Sabot HP slug 27% (206 / 14); SuperFormance HP slug 25% (220 / 5); 8.5mm Magnum buckshot 23% (50 × 8 / 2); flechette 11% (25 × 8 / 31); Piranha 6%; AP-20 slug 5% (164 / 37) |
| 5.45 ammo | PP 84% (51 / 34); BT 12% |
| Head | BOSS cap, no armor |
| Face | welding mask "Gorilla" 73% or "UBEY" 25%: class 5 armored steel, 40 durability, covering face, top, ears, eyes and jaw. CQCM mask 2% |
| Armor | Crye AVS (Tagilla Edition) 79%: **Cult Termite class 6 front plate**, Global Armor steel class 4 back plate, class 3 soft armor. First Spear Strandhogg 21%: NewSphereTech class 4 plates front and back, class 2 soft armor |

Ammo pairs are damage / penetration; buckshot is per pellet.

# Killa

| Slot | Most common (share) |
|---|---|
| Weapon | RPK-16 78% (650 rpm); AKMS 11%; Vityaz 11%. Pistol: TT-33 99% |
| 5.45 ammo | BT 75%; BP 12%; PS 7%; PPBS 6% |
| Helmet | Maska-1SCh Killa Edition 91%: class 4 steel top, back and ears, plus a class 6 face shield that always spawns |
| Armor | 6B13 M Killa Edition: Granit 4 class 5 plates front and back, class 3 soft armor including the collar and groin |

# AI PMCs, Rogues, Raiders

- **AI PMC (USEC):** M4A1 18%, AUG A3 8%. 5.56 ammo FMJ 47%, M855 40%. Helmet class 3–4 99% of the time. Plate carriers mostly class 4 plates.
- **AI PMC (BEAR):** AK-74M 24%, AK-104 20%. 5.45 PS 85%. Helmet 98%.
- **Rogue:** M4A1 17%, MCX .300 BLK 10%, SCAR-L 9%. 5.56 M855 45%. Helmet 89% (mostly class 4). MBSS rig with class 3 plates 43%.
- **Raider:** a wide weapon spread (AKS-74UN 8%, M4A1 6%). Helmet 94%, mostly caps. Armor class 3–4.
- **PMC loadouts vary by difficulty** in 1.3.5 (for example, easy USECs carry the MP5 45% of the time). Rogue and Raider loadouts don't.
