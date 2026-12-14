# tarkov-kb

An open knowledge base on Escape from Tarkov mechanics, written to be read by people in Obsidian and used by AI agents to answer loadout questions. It starts with ballistics: penetration, armor wear, blunt damage and hits to kill.

The aim is to let you ask "which ammo should I run against a class 5 plate carrier, and how many hits does it take?" and get an answer that is computed from current stats, comes from documented formulas, and states its assumptions.

## Read it

**The recommended way to read it is Obsidian.** Open the folder as a vault and start at **`Start Here.md`**: the callout boxes, colors and math render the way they were designed. When Obsidian asks whether to trust the vault's plugins, say yes. There are two: Minimal Theme Settings, which sets the look, and Latex Suite, which gives math-typing shortcuts when you edit (type `mk` for inline math, `dm` for a display equation).

Each mechanic page has:
- a plain-words summary and a one-line takeaway;
- the formula;
- a worked example with numbers;
- the caveats, including where sources disagree.

The pages also work on GitHub: links, figures, tables and math all render there, but the callout boxes show as plain quotes with their `[!type]` tag. Start at [Start Here](Start%20Here.md).

| Folder or file | What's there |
|---|---|
| `Start Here.md` | overview, reading order, every page, what's not covered yet |
| `Mechanics/` | one page per mechanic, plus *Hits to Kill*, the how-to for comparing ammo |
| `Sources/` | one page per source: official patch notes, the TarkovGunsmith engine, the tarkov.dev API |
| `tools/ballistics.py` | the formulas as code, including a Monte Carlo kill curve (Python 3, standard library only) |
| `_templates/` | page templates for contributors |
| `AGENTS.md` | the rules agents follow: answering questions, adding sources, keeping claims checkable |

## Ask an agent

Start Claude Code (or any agent pointed at `AGENTS.md`) in the folder and ask something like: "Compare M995 and M855A1 against a fresh class 5 plate over class 3 soft armor: hits to kill on the thorax." The agent fetches live stats from the [tarkov.dev API](https://api.tarkov.dev/graphql), runs them through `tools/ballistics.py`, and cites the pages it used. Item stats are never copied into the repo, because they change with patches.

To compute directly:

```python
import sys; sys.path.insert(0, "tools")
from ballistics import Layer, kill_curve
plate = Layer(armor_class=4, max_durability=50, durability=50, destructibility=0.5, is_plate=True)
print(kill_curve(hp=85, layers=[plate], damage=55, pen=40, armor_damage_pct=50)[:6])
```

Run `python3 tools/ballistics.py` for the self-checks.

## Accuracy

Most of these mechanics are reverse-engineered by the community, and a patch can change any of them. Every claim names its source and the date or patch it applies to, and the pages say where sources disagree. Treat the outputs as a way to compare options, not as exact game values.

## Contributing

Corrections and new sources are welcome. Follow `AGENTS.md`:
- cite every claim;
- date anything a patch can change;
- restate formulas in your own words rather than pasting code or wiki text;
- update `tools/ballistics.py` and its checks when a formula changes.

## Credits

- [TarkovGunsmith](https://github.com/Xerxes-17/TarkovGunsmith), for its ballistics engine and test-data fits.
- [tarkov.dev](https://tarkov.dev), for the item API.
- Battlestate Games, for the patch notes.
- [Minimal](https://github.com/kepano/obsidian-minimal) and [Minimal Theme Settings](https://github.com/kepano/obsidian-minimal-settings) by Steph Ango (MIT), bundled in `.obsidian/`.

## License

MIT, see `LICENSE`. The bundled theme and plugins keep their own MIT licences.

This is a fan project. It is not affiliated with or endorsed by Battlestate Games, and Escape from Tarkov is their trademark.
