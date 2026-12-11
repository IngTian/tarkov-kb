"""Reproduces the tables on Mechanics/Time to Kill.md: you vs Tagilla, Tagilla vs you, and the duel.

Every assumption (kits, hit rates, hit splits, timings) is set below; change them and rerun.
Usage: python3 tools/example_tagilla.py   (about a minute)
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from combat import *  # noqa: E402,F403
def tagilla(plate_share=0.7):
    plate=load_armor("Cult Termite ballistic plate"); soft=load_armor("Crye Precision AVS plate carrier (Tagilla Edition)","Soft_armor_front"); mask=load_armor('Tagilla\'s welding mask "Gorilla"')
    return Target(dict(BOT_HP["tagilla"]),[Zone("thorax",plate_share,[plate,soft]),Zone("thorax",1-plate_share,[soft]),Zone("head",1.0,[mask])])
def player(plate_share=0.7):
    plate=load_armor("Granit 4 ballistic plate (Front)"); soft=load_armor("6B13 M assault armor (Killa Edition)","Soft_armor_front")
    helm=load_armor("Ops-Core FAST MT Super High Cut helmet (Black)","Helmet_top")
    return Target(dict(PLAYER_HP),[Zone("thorax",plate_share,[plate,soft]),Zone("thorax",1-plate_share,[soft]),Zone("stomach",1.0,[soft]),Zone("head",0.4,[helm]),Zone("head",0.6,[])])
def acc(hit, split): return {p:hit*w for p,w in split.items()}
CENTER={"thorax":.50,"stomach":.20,"left_arm":.075,"right_arm":.075,"left_leg":.05,"right_leg":.05,"head":.05}
LOW={"thorax":.15,"stomach":.25,"left_arm":.025,"right_arm":.025,"left_leg":.275,"right_leg":.275}
BOT={"thorax":.65,"stomach":.20,"left_arm":.05,"right_arm":.05,"head":.05}
def us(ammo, split, hit=0.4): return Shooter(load_ammo(ammo), rpm=800, accuracy=acc(hit,split), first_shot_s=0.3, mag_size=30, reload_s=3.0)
def tag_delay(aim):
    return lambda rng: (0.1*rng.uniform(0.8,1.2) if rng.random()<0.8 else 0.0) + aim
def tag(ammo, aim=0.5, hit=0.9): return Shooter(load_ammo(ammo), rpm=450, accuracy=acc(hit,BOT), first_shot_s=tag_delay(aim), forced_misses=1, mag_size=10, reload_s=3.0)
def show(label, times):
    s=summarize(times); print(f"{label:<52} P(kill)={s['p_kill']:.2f} p10={s['p10']:.2f}s median={s['median']:.2f}s p90={s['p90']:.2f}s")
print("== Us vs Tagilla (40% of shots hit, M4A1 800 rpm, 30-rd mags, 3 s reload, first shot 0.3 s)")
for ammo in ("5.56x45mm M855","5.56x45mm M855A1","5.56x45mm M995"):
    for name,split in (("center",CENTER),("low",LOW)):
        show(f"{ammo} aim {name}", time_to_kill(tagilla(), us(ammo,split), trials=8000, max_shots=400))
print("== Tagilla vs us (Saiga-12K 450 rpm, 10-rd mags, 90% hit after 1 bad shot, aim 0.5 s)")
for ammo in ("12/70 Copper Sabot Premier HP slug","12/70 SuperFormance HP slug","12/70 8.5mm Magnum buckshot","12/70 flechette","12/70 AP-20 armor-piercing slug"):
    show(ammo, time_to_kill(player(), tag(ammo), trials=8000))
show("Copper Sabot, aim time 0.2 s", time_to_kill(player(), tag("12/70 Copper Sabot Premier HP slug",aim=0.2), trials=8000))
show("Copper Sabot, aim time 1.0 s", time_to_kill(player(), tag("12/70 Copper Sabot Premier HP slug",aim=1.0), trials=8000))
print("== Duel: P(we kill Tagilla first)")
mix=[("12/70 Copper Sabot Premier HP slug",27.14),("12/70 SuperFormance HP slug",25.42),("12/70 8.5mm Magnum buckshot",23.32),("12/70 flechette",11.43),("12/70 piranha",6.11),("12/70 AP-20 armor-piercing slug",4.80)]
tot=sum(w for _,w in mix)
for ammo in ("5.56x45mm M855","5.56x45mm M995"):
    for name,split in (("center",CENTER),("low",LOW)):
        for aim in (0.5,):
            r=sum(w*duel(player(),us(ammo,split),tagilla(),tag(a,aim),trials=3000)["win"] for a,w in mix)/tot
            print(f"{ammo} aim {name}: P(win) vs Tagilla's ammo mix = {r:.2f}")
print("== Sensitivity: P(win), Tagilla on Copper Sabot slugs")
for th in (0.9,0.5,0.3):
    for ammo,split,name in (("5.56x45mm M855",LOW,"M855 low"),("5.56x45mm M995",CENTER,"M995 center")):
        for oh in (0.4,0.6):
            r=duel(player(),us(ammo,split,oh),tagilla(),tag("12/70 Copper Sabot Premier HP slug",0.5,th),trials=3000)["win"]
            print(f"Tagilla hit {th:.0%}  us {name} {oh:.0%}: P(win)={r:.2f}")
