> [!info]
> **Type:** Explainer · **Updated:** 2026-12-11 · **Game version:** 1.3.5
> **Tags:** #Type/Explainer #Topic/AI
> **Depends On:** [Anatomy of a Hit](Anatomy%20of%20a%20Hit.md)
> **Sources:** [SPT Database](../Sources/SPT%20Database.md), [Bot AI Code](../Sources/Bot%20AI%20Code.md)
> **Code:** `Shooter(first_shot_s=..., forced_misses=...)` in `tools/combat.py`
> **Data:** [Bots](../Data/Bots.md)

# Summary

Bots (bosses like Tagilla, AI PMCs, Rogues, Raiders) don't aim like players. Each one runs the same pipeline with its own numbers:

1. It has to **see** you.
2. It may add a short **first-contact delay**.
3. It **aims** for a while. It won't fire until aiming is complete.
4. It fires at a point near your torso, offset by a random **"ball"** that shrinks the longer it keeps aiming.
5. It throws in some **deliberate misses**, more of them at longer range.
6. It holds the trigger in short **bursts**.

Once a bot's bullet lands, everything in [Anatomy of a Hit](Anatomy%20of%20a%20Hit.md) applies unchanged.

> [!abstract] In one line
> A boss up close is slow to start (seeing, then aiming) but deadly once aimed. Within about 25 m Tagilla's settled aim is off by only centimetres. AI PMCs aim faster but scatter more, and at 50 m they miss a lot.

> [!warning] What this page rests on
> - **The numbers** come from the game data that SPT redistributes. A community fork carries the current game version, 1.3.5 ([SPT Database](../Sources/SPT%20Database.md)).
> - **How they combine** comes from the community's reading of the decompiled game client, cross-checked against the SAIN mod ([Bot AI Code](../Sources/Bot%20AI%20Code.md)). The formulas below are paraphrased, not copied.
> - **Two things are unknown,** so a bot's exact hit chance can't be derived yet: the curves that turn distance and angle into aim time, and the size of the body hitboxes. [Time to Kill](Time%20to%20Kill.md) therefore treats the bot's hit rate as a setting and shows how much it matters.

# 1. Seeing you

A bot needs a moment to notice you. That time is $1 / (\text{VISIBILITY\_CHANGE\_SPEED} \times f)$, where $f$ combines your distance, stance, the angle off its view, foliage, weather, and whether it has seen you before. The curves inside $f$ aren't public. Bots also have a view cone and a range: Tagilla 180° and 137 m, PMCs 70° and 127 m with their role preset.

# 2. First-contact delay

On first contact, a bot adds a delay with probability FIRST_CONTACT_ADD_CHANCE_100. The delay is FIRST_CONTACT_ADD_SEC × a random factor between 0.8 and 1.2.

| | Chance | Delay |
|---|---|---|
| Tagilla, Killa | 80% | about 0.1 s |
| PMC, Raider, Rogue (role preset) | 80% (Rogue 40%) | about 0.75 s |

# 3. Aim time

> [!formula] Time to finish aiming (paraphrased)
> $$t_{\text{aim}} = \Big(\text{BOTTOM\_COEF} \cdot c_{\text{cover}} + \text{angle}(\theta) \cdot \text{dist}(d) \cdot \text{AccuratySpeed} \cdot c_{\text{panic}} + \text{delay}\Big) \cdot c_{\text{move}}$$
> capped at MAX_AIM_TIME. The bot fires only once aiming is complete.
> - $c_{\text{cover}}$ = COEF_FROM_COVER when the bot is in cover; $c_{\text{panic}}$ = PANIC_COEF; $c_{\text{move}}$ = TIME_COEF_IF_MOVE when it's moving.
> - The angle and distance curves are unknown.

For Tagilla this puts aim time somewhere between about 0.1 s (BOTTOM_COEF) and 1.5 s (MAX_AIM_TIME). The bot re-aims after one or two trigger pulls, or when you move far enough.

# 4. The aim "ball", and how it shrinks

The bot aims at your torso whenever it can see it. Otherwise it picks a random body part, never the legs. It fires at that point plus a random offset.

> [!formula] Size of the ball (paraphrased)
> $$L = (\text{BASE\_SHIEF} + d)^{\,\text{SCATTERING\_DIST\_MODIF}} \times \text{ScatteringPerMeter}$$
> - With shotguns and pistols, the "close" versions of both settings are used.
> - $L$ is scaled by HARD_AIM (0.75 when aiming down sights), by panic, by moving, and by any map modifier. Lighthouse and Reserve scale it by 0.6, a tighter ball.
> - Inference: the code treats this scaled value as an angle in degrees. The horizontal offset comes from it scaled by XZ_COEF, and the vertical offset spans ±0.2 × the value. Both are drawn from a bell curve centered on the aim point.

> [!formula] The shrink
> The offset is multiplied by a factor that starts at 1 and falls linearly while the bot keeps aiming:
> $$s(t) = \max\left(\text{MAX\_AIMING\_UPGRADE\_BY\_TIME},\; \frac{\text{MAX\_AIM\_PRECICING} - t \cdot \text{BETTER\_PRECICING\_COEF}}{\text{MAX\_AIM\_PRECICING}}\right)$$
> - **Tagilla:** shrinks to 0.25 of the starting ball after 1.67 s.
> - **AI PMCs** (role preset): only shrink to 0.85, and get there after 0.33 s.

> [!example] Offsets by distance, start of aiming → settled (inference, see above)
>
> | | 10 m | 25 m | 50 m |
> |---|---|---|---|
> | Tagilla, shotgun: horizontal | ±1 cm → ±0.3 cm | ±4.5 cm → ±1.1 cm | ±14 cm → ±3.4 cm |
> | Tagilla, shotgun: vertical | ±6 cm → ±1.5 cm | ±10 cm → ±2.6 cm | ±16 cm → ±3.9 cm |
> | AI PMC, rifle: horizontal | ±3 cm → ±2.4 cm | ±15 cm → ±12 cm | ±51 cm → ±43 cm |
> | AI PMC, rifle: vertical | ±8 cm → ±7 cm | ±17 cm → ±14 cm | ±29 cm → ±25 cm |
>
> A torso is roughly 40 cm wide. Up close, Tagilla's settled aim is effectively perfect. At 50 m a PMC's offsets reach past the edges of a torso often.

# 5. Deliberate misses

- **Bad shots.** The bot's first $\lfloor \ln(1.2 + 0.2\,d) \rfloor$ shots at you miss on purpose, offset by about 1 m. That's 0 shots under 7.6 m, 1 shot up to 31 m, 2 up to 94 m, and 3 beyond.
- **Facing away.** If you're turned away from it, the next shot misses, with chance NEXT_SHOT_MISS_CHANCE_100: Tagilla and PMCs 100%, Rogues 10%.
- **Hard to see.** On first contact beyond 60 m with a target that's hard to see, the next 2 shots miss.

# 6. Bursts and recoil

- **Single shots:** the trigger is held 0.14 s, and the next pull waits 0.2 s × a random factor between 0.5 and 1.5.
- **Full auto:** bursts last BASE_AUTOMATIC_TIME × a random factor between 0.7 and 1.3 (Tagilla 0.4 s, PMCs 0.2 s). Switching to auto also scales the ball up (× 1.1 to 1.5).
- **Recoil:** full-auto recoil climbs per shot in proportion to distance and decays afterwards.

# Bot numbers

| Setting | Tagilla = Killa | PMC = Raider | Rogue |
|---|---|---|---|
| Max aim time (s) | 1.5 | 1.5 | 1.1 |
| BOTTOM_COEF | 0.1 | 0.1 | 0.01 |
| Aim ball floor (MAX_AIMING_UPGRADE_BY_TIME) | 0.25 | 0.85 with preset | 0.85 with preset |
| ScatteringPerMeter / close | 0.1 / 0.1 | 0.085 with preset / 0.12 | 0.085 with preset / 0.12 |
| SCATTERING_DIST_MODIF / close | 0.45 / 0.6 | 0.8 with preset / 0.6 | 0.8 with preset / 0.6 |
| First-contact delay | 80% × 0.1 s | 80% × 0.75 s with preset | 40% × 0.75 s with preset |
| Visible distance / angle | 137 m / 180° | 127 m / 70° with preset | 127 m / 70° with preset |

"With preset" means the role preset in `globals.json` overrides the bot's own file. There is no preset for Tagilla or Killa. For these bots, every difficulty level has the same settings. Health and loadouts are on [Bots](../Data/Bots.md).

# Caveats

> [!warning] Unknowns
> 1. The angle and distance curves for aim time, and the vision curves. Aim time can only be bounded.
> 2. Body hitbox sizes. A bot's per-shot hit chance can't be computed yet.
> 3. Whether the decompiled client matches the current game version exactly. It is a slightly older build.
> 4. Whether missing settings fall back to the client's defaults (assumed here: BAD_SHOOTS_MIN = MAX = 0).
> 5. The SPT single-player mod SAIN replaces much of this. It describes vanilla, live-game bots, not SAIN.
