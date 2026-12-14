> [!info]
> **Type:** Source (community reverse engineering) · **Read:** 2026-12-11
> **Tags:** #Type/Source #Topic/AI
> **Where:** the decompiled game client as studied by the SPT modding community (the build behind SPT 4.0, slightly older than 1.3.5; not linked, because it is Battlestate's proprietary code), cross-checked against the SAIN mod, https://github.com/Solarint/SAIN (commit `005a740`, `Patches/Shoot/AimDataPatches.cs`)
> **Used by:** [How Bots Shoot](../Mechanics/How%20Bots%20Shoot.md)

# Summary

The game client decides how a bot turns its settings ([SPT Database](SPT%20Database.md)) into a shot. The client is closed source, so the evidence is the community's decompiled copy, read only for behaviour. A second, independent check is SAIN, an open mod that replaces parts of the bot aiming: its code reproduces the vanilla formulas before changing them, and a comment in it documents the vanilla aim-point formula. That matches the decompiled client. Neither repository has a licence, so [How Bots Shoot](../Mechanics/How%20Bots%20Shoot.md) paraphrases the formulas and copies no code.

# What it shows

> [!quote] Vanilla behaviour (decompiled client)
> - **Aim time:** a base term (`BOTTOM_COEF`, scaled in cover), plus angle curve × distance curve × `AccuratySpeed` (× panic), plus the first-contact delay. All of it is scaled when moving and capped at `MAX_AIM_TIME`. The bot fires only once aiming is complete.
> - **Aim point:** the target point, plus an offset, times a factor that falls from 1 to `MAX_AIMING_UPGRADE_BY_TIME` over time, plus recoil on full auto.
> - **Offset size:** $(\text{BASE\_SHIEF} + d)^{\text{SCATTERING\_DIST\_MODIF}} \times$ scatter, with "close" values for shotguns and pistols. It is then shaped by `XZ_COEF` (horizontal) and the Y offset coefficients (vertical), drawn from a truncated bell curve.
> - **Deliberate misses:** $\lfloor \ln(1.2 + 0.2\,d) \rfloor$ extra "bad shots" by distance; misses when the target faces away; misses on hard-to-see first contact.
> - **Targeting:** the torso when visible; otherwise a random part, never the legs.

> [!quote] What SAIN changes (not vanilla)
> SAIN, which runs only in single-player SPT:
> - adds an aim-down-sights speed-up and a close-quarters speed-up to aim time;
> - uses `COEF_IF_MOVE` where vanilla uses `TIME_COEF_IF_MOVE`;
> - drops the bad-shot and recoil terms from the aim point;
> - stops head aim at players by default.
>
> Its comment on the vanilla formula is the cross-check.

> [!warning] Not in either source
> - The angle, distance and vision curves (stored in a Unity asset).
> - Hitbox sizes.
> - Whether the decompiled build matches 1.3.5 exactly. 1.3.5 adds a setting, `GainSightCoef`, that the decompiled build doesn't have.
