"""Regenerate the figures on the mechanic pages from the formulas in ballistics.py.

Needs matplotlib (the rest of tools/ is standard library only):
    uv run --with matplotlib tools/figures.py
Writes PNGs to assets/Mechanics/ and prints the tables the pages quote.
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ballistics import pen_chance, reduction, resistance
from combat import ricochet_chance
from matplotlib.patches import Arc, Circle

OUT = Path(__file__).resolve().parent.parent / "assets" / "Mechanics"
CLASS_COLORS = {1: "#2563eb", 2: "#0891b2", 3: "#16a34a", 4: "#a16207", 5: "#ea580c", 6: "#dc2626"}
DUR_COLORS = ((100, "#7f1d1d"), (75, "#b91c1c"), (50, "#ea580c"), (25, "#ca8a04"))
LEVELS = (0.25, 0.5, 0.75)
P_GRID = [i / 100 for i in range(0, 8001)]  # penetration 0..80 in steps of 0.01


def style(ax, title, xlabel, ylabel):
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=150)
    plt.close(fig)


def first_reach(f, target):
    """Smallest penetration on the grid where f reaches target."""
    return next(p for p in P_GRID if f(p) >= target)


def plate_alone(p, dur):
    return pen_chance(p, 5, dur)


def plate_and_soft(p, dur):
    """Class 5 plate at `dur`, then a new class 3 soft layer hit by the reduced round."""
    return pen_chance(p, 5, dur) * pen_chance(p * reduction(p, 5, dur), 3, 100)


def plot_curve(ax, f, color, label, **kw):
    """Plot f over P_GRID, breaking the line at jumps so they don't draw as vertical strokes."""
    xs, ys = [], []
    for p in P_GRID:
        y = 100 * f(p)
        if ys and ys[-1] is not None and y - ys[-1] > 1.5:
            xs.append(p)
            ys.append(None)
        xs.append(p)
        ys.append(y)
    ax.plot(xs, [float("nan") if y is None else y for y in ys], color=color, label=label, **kw)


def armor_resistance():
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    ds = [i / 4 for i in range(401)]
    for c, col in CLASS_COLORS.items():
        ax.plot(ds, [resistance(c, d) for d in ds], color=col, lw=2)
        ax.text(102, resistance(c, 100), f"class {c}", va="center", fontsize=8, color=col)
        for d in (25, 50, 75, 100):
            a = resistance(c, d)
            ax.plot(d, a, "o", ms=4.5, color=col)
            ax.annotate(f"{a:.1f}", (d, a), textcoords="offset points", xytext=(0, 6),
                        ha="center", fontsize=8, color=col)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlim(0, 114)
    ax.set_ylim(0, 68)
    style(ax, "Armor resistance vs durability", "durability (%)", "resistance A")
    save(fig, "armor-resistance.png")

    rows = ["| Class | 0% | 25% | 50% | 75% | 100% |", "|---|---|---|---|---|---|"]
    rows += [f"| {c} | " + " | ".join(f"{resistance(c, d):.1f}" for d in (0, 25, 50, 75, 100)) + " |"
             for c in CLASS_COLORS]
    return rows


def penetration_class4():
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    for dur, col in ((100, "#a16207"), (50, "#ea580c"), (25, "#dc2626")):
        a = resistance(4, dur)
        plot_curve(ax, lambda p: pen_chance(p, 4, dur), col, f"{dur}% durability (A = {a:.1f})", lw=2)
        ax.axvline(a, color=col, lw=0.8, ls=":")
    ax.axhline(90, color="#9ca3af", lw=0.8, ls="--")
    ax.text(1, 91.5, "90% at P = A", fontsize=8, color="#6b7280")
    ax.set_xlim(0, 75)
    ax.set_ylim(0, 105)
    ax.legend(fontsize=8, loc="center right")
    style(ax, "Class 4 armor: chance to penetrate one layer", "bullet penetration P", "chance (%)")
    save(fig, "penetration-class4.png")


def penetration_class5(name, f, title, ghost=None):
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    for dur, col in DUR_COLORS:
        plot_curve(ax, lambda p: f(p, dur), col, f"plate at {dur}%", lw=2)
        if ghost:
            plot_curve(ax, lambda p: ghost(p, dur), col, None, lw=1, ls="--", alpha=0.6)
        for lvl in LEVELS:
            p = first_reach(lambda q: f(q, dur), lvl)
            ax.plot(p, 100 * lvl, "o", color=col, ms=4.5, zorder=4)
            right = dur == 100
            ax.annotate(f"{p:.1f}", (p, 100 * lvl), textcoords="offset points",
                        xytext=(5, 0) if right else (-5, {75: -9, 50: 8}.get(dur, 0)),
                        ha="left" if right else "right", va="center", fontsize=7.5, color=col,
                        fontweight="bold", zorder=5, bbox=dict(fc="white", ec="none", alpha=0.8, pad=0.5))
    for lvl in LEVELS:
        ax.axhline(100 * lvl, color="#9ca3af", lw=0.8, ls=":")
        ax.text(1, 100 * lvl + 1.5, f"{int(100 * lvl)}%", fontsize=8, color="#6b7280")
    ax.set_xlim(0, 80)
    ax.set_ylim(0, 105)
    ax.legend(fontsize=8, loc="lower right")
    style(ax, title, "bullet penetration P", "chance (%)")
    save(fig, name)


def ricochet_angle(z=70):
    """Diagram: how the impact angle is measured on a round helmet, and the rim where it can ricochet."""
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    ax.add_patch(Circle((0, 0), 1, fc="#e5e7eb", ec="#374151", lw=2))
    ax.text(0.25, -0.05, "helmet\n(cross-section)", fontsize=9, color="#374151", ha="center")
    for t1, t2 in ((90, 90 + (90 - z)), (270 - (90 - z), 270)):
        ax.add_patch(Arc((0, 0), 2, 2, theta1=t1, theta2=t2, color="#f59e0b", lw=7, alpha=0.8))
    ax.annotate(f"rim where θ ≥ {z}°\n(ricochet possible)", xy=(-0.1, 1.0), xytext=(0.45, 1.18), fontsize=8,
                color="#92400e", ha="left", arrowprops=dict(arrowstyle="-", color="#92400e", lw=0.8))
    for h, col in ((0.0, "#2563eb"), (0.5, "#16a34a"), (math.sin(math.radians(80)), "#dc2626")):
        th = math.degrees(math.asin(h))
        xi = -math.sqrt(1 - h * h)
        ax.annotate("", xy=(xi, h), xytext=(-2.4, h), arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
        ax.plot([xi, 1.6 * xi], [h, 1.6 * h], ls="--", color=col, lw=1.2)
        if th > 0.5:
            ax.add_patch(Arc((xi, h), 0.55, 0.55, theta1=math.degrees(math.atan2(h, xi)), theta2=180, color=col, lw=1.6))
        tag = "  head-on" if th < 0.5 else "  grazing" if th > 60 else ""
        ax.text(-2.4, h + 0.07, f"θ = {th:.0f}°{tag}", fontsize=9, color=col, fontweight="bold")
    ax.text(-2.4, -1.12,
            "Bullets fly left to right. Dashed line: perpendicular to the surface at the impact point.\n"
            "θ is the angle between the bullet's path and that perpendicular:\n"
            "head-on is θ = 0°, a full graze is θ = 90°.\n"
            "Measured from the surface instead, the same angles are 90° − θ (head-on = 90°).",
            fontsize=8.5, color="#374151", va="top")
    ax.set_xlim(-2.5, 1.15)
    ax.set_ylim(-1.75, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("How the impact angle θ is measured")
    save(fig, "ricochet-angle.png")


def ricochet_curve():
    """Ricochet chance against impact angle for two helmets, from the helmet numbers alone."""
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ts = [i / 10 for i in range(901)]
    for label, par, col in (("Tagilla's welding mask, Altyn (x 0.4, y 0.9, z 70°)", (0.4, 0.9, 70), "#dc2626"),
                            ("Kiver-M (x 0.2, y 0.7, z 85°)", (0.2, 0.7, 85), "#2563eb")):
        ys = [100 * ricochet_chance(t, par) for t in ts]
        z = par[2]
        ax.plot([t for t in ts if t < z], [y for t, y in zip(ts, ys) if t < z], color=col, lw=2, label=label)
        ax.plot([t for t in ts if t >= z], [y for t, y in zip(ts, ys) if t >= z], color=col, lw=2)
        ax.plot(z, 100 * par[0], "o", color=col, ms=4.5)
        ax.plot(z, 0, "o", mfc="white", mec=col, ms=4.5)
    ax.set_xticks([0, 15, 30, 45, 60, 70, 75, 85, 90])
    ax.set_xlim(0, 92)
    ax.set_ylim(0, 100)
    ax.legend(fontsize=8, loc="upper left")
    style(ax, "Ricochet chance by impact angle (helmet numbers alone)", "impact angle θ from the perpendicular (°)",
          "ricochet chance (%)")
    save(fig, "ricochet-chance.png")


def class5_table():
    rows = ["| Plate durability | Plate $A$ | Layers | 25% | 50% | 75% | 90% |", "|---|---|---|---|---|---|---|"]
    for dur, _ in DUR_COLORS:
        for label, f in (("plate alone", plate_alone), ("plate + soft", plate_and_soft)):
            cells = " | ".join(f"{first_reach(lambda q: f(q, dur), t):.1f}" for t in (0.25, 0.5, 0.75, 0.9))
            rows.append(f"| {dur}% | {resistance(5, dur):.1f} | {label} | {cells} |")
    return rows


if __name__ == "__main__":
    # Self-checks against hand computations on the pages.
    assert abs(resistance(4, 100) - 40.24) < 0.01 and abs(resistance(4, 0) - 3.96) < 0.01
    assert abs(plate_alone(44, 100) - 0.303) < 0.001
    assert abs(plate_and_soft(44, 100) - 0.303 * 0.921) < 0.002
    assert abs(first_reach(lambda q: plate_alone(q, 100), 0.5) - (resistance(5, 100) - 15 + 125 ** 0.5)) < 0.01

    print("\n".join(armor_resistance()), end="\n\n")
    penetration_class4()
    penetration_class5("penetration-class5-plate.png", plate_alone, "Class 5 plate alone: chance to penetrate")
    penetration_class5("penetration-class5-plus-soft3.png", plate_and_soft,
                       "Class 5 plate + new class 3 soft armor: chance to get through both", ghost=plate_alone)
    print("\n".join(class5_table()))
    ricochet_angle()
    ricochet_curve()
    print(f"\nwrote figures to {OUT}")
