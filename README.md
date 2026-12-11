# tarkov-kb

An open knowledge base on Escape from Tarkov mechanics, built for AI agents to read and keep up to date, and laid out so you can browse it in Obsidian. It starts with ballistics: penetration, armor damage, blunt damage and hits to kill.

The aim is to let you ask an agent "which ammo should I run against a class 5 plate carrier, and how many hits does it take?" and get an answer that is computed from current stats, comes from documented formulas, and states its assumptions.

## How it works

- `wiki/concepts/` explains each mechanic: the formula, where it came from, and how far to trust it.
- `wiki/sources/` records each source: official patch notes, community engines, the tarkov.dev API. It also notes where sources disagree.
- `tools/ballistics.py` implements the formulas, including a Monte Carlo kill curve over plate and soft armor layers. Python 3, standard library only.
- Item stats are never copied in. Agents fetch them live from the [tarkov.dev API](https://api.tarkov.dev/graphql), because stats change with patches.

`AGENTS.md` is the rulebook agents follow: how to answer questions, add sources and keep claims checkable. Claude Code loads it automatically through `CLAUDE.md`. Point other agents at `AGENTS.md`.

## Use it

1. Clone the repo, and if you like, open the folder as an Obsidian vault.
2. Start your agent in the folder and ask a question. For example: "Compare M995 and M855A1 against a fresh class 5 plate over class 3 soft armor: hits to kill on the thorax."
3. Run the self-checks with `python3 tools/ballistics.py`.

To compute directly:

```python
import sys; sys.path.insert(0, "tools")
from ballistics import Layer, kill_curve
plate = Layer(armor_class=4, max_durability=50, durability=50, destructibility=0.5, is_plate=True)
print(kill_curve(hp=85, layers=[plate], damage=55, pen=40, armor_damage_pct=50)[:6])
```

## Accuracy

Most of these mechanics are reverse-engineered by the community, and a patch can change any of them. Every claim names its source and the date or patch it applies to, and the pages say where sources disagree. Start with `wiki/overview.md` for what's covered and what's still missing. Treat the outputs as a way to compare options, not as exact game values.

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

## License

MIT, see `LICENSE`.

This is a fan project. It is not affiliated with or endorsed by Battlestate Games, and Escape from Tarkov is their trademark.
