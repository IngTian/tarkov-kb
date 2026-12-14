# tarkov-kb — agent schema

A knowledge base on Escape from Tarkov mechanics, written and maintained by LLM agents and readable in Obsidian. It follows Karpathy's "LLM wiki" pattern (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). People add sources and ask questions. The agent reads the sources, writes and cross-links the pages, and answers from them, so knowledge builds up instead of being re-derived every session. Read this file before any operation.

## Scope

**In:** how the game's systems work, with the evidence behind each claim. It starts with ballistics: penetration, armor durability, damage, health and hits to kill. Other systems (recoil, ergonomics, medical, bleeds) are welcome under the same rules.

**Out:**
- Hand-written item stat tables. Stats change with patches, so they live only in the generated `Data/` and `db/`, dated by snapshot.
- Copyrighted text or code. Pages restate a formula or a fact in their own words and cite where it came from. Don't paste wiki prose or source code into this repository.
- Cheats, exploits and anything that breaks the game's rules.

## Layout

- `Start Here.md`: the landing page. A plain-words overview, the reading order, the table of every page, and what isn't covered yet. Every new page gets a row here.
- `Mechanics/`: one page per mechanic or how-to, as one current account resting on the source pages.
- `Sources/`: one page per source: an official patch note, a community engine, an API schema. It says what the source is, where to find it (a permalink or commit hash), what it says, and where it disagrees with other sources.
- `Log.md`: the append-only history.
- `_templates/`: page templates (`Mechanic.md`, `Source.md`), callout inserts, and math statements for derivations (`Axiom`, `Definition`, `Theorem`, `Lemma`, `Proposition`, `Corollary`, `Property`, `Proof`, `Solution`, `Remark`, `Comment`), used with Obsidian's core Templates plugin. Their styles are in `.obsidian/snippets/kb-math.css`.
- `tools/ballistics.py`: the formulas on the mechanic pages. `tools/combat.py`: shot-by-shot fights (accuracy, ricochet, armor stacks per zone, limb spreading, time to kill). `tools/build_data.py`: regenerates `db/` and `Data/` from live data. Standard library only; running `ballistics.py` or `combat.py` runs its self-checks.
- `tools/figures.py`: regenerates the figures in `assets/Mechanics/` from `ballistics.py` and prints the tables the pages quote. It needs matplotlib: `uv run --with matplotlib tools/figures.py`.
- `assets/`: images embedded in pages with relative paths (see Links and images). Generated, so rerun `tools/figures.py` rather than editing them.
- `Data/` (generated tables) and `db/` (the same data as CSV and JSON for code). Never edit them by hand; rerun `tools/build_data.py`. The exception is `Data/Bots.md`, kept by hand from the SPT database (CC BY-NC-SA: restate numbers, never copy its files).
- `.obsidian/`: the shared look. Minimal theme, Minimal Settings, and the `kb-callouts` and `kb-tables` snippets. `app.json` makes Obsidian insert relative markdown links, so links added there follow the convention below.

## Pages

Pages are read by people as much as by agents, so they're written to be read top to bottom.

- **Names:** Title Case filenames with spaces. The filename is the page title.
- **Links and images:** use relative markdown paths, never `[[wikilinks]]` or `![[embeds]]`, so every link and image works both in Obsidian and on GitHub. Write spaces as `%20`.
  - Same folder: `[Penetration Chance](Penetration%20Chance.md)`.
  - Another folder: `[tarkov.dev API](../Sources/tarkov.dev%20API.md)`.
  - Images: `![armor resistance](../assets/Mechanics/armor-resistance.png)`.
- **Brief:** every page opens with an `> [!info]` callout holding Type, Updated (or Date and Read for sources), Game version, Tags (`#Type/...`, `#Topic/...`), Depends On, Sources or Used by, and Code. Copy the shape from `_templates/`.
- **Mechanic pages** have these sections, in order:
  1. `# Summary`: plain words, before any formula, ending with an `> [!abstract] In one line` takeaway.
  2. `# Formula`: one `> [!formula]` callout per formula, with LaTeX in `$...$`.
  3. `# Worked example`: an `> [!example]` callout with numbers computed by `tools/ballistics.py`. Label made-up items "Illustrative".
  4. `# Caveats`: `> [!warning]` for disagreements, unverified values and model limits, `> [!note]` for asides.
- **Source pages:** `# Summary`, `# What it says` (`> [!quote]`, paraphrased or translated), and the disagreements as `> [!warning]` callouts.
- **Callout types** are info, abstract, formula, example, warning, note and quote, each styled in `.obsidian/snippets/kb-callouts.css`. A new type needs its own block there, or it renders without a background.
- **Tables:** inside `$...$` in a table, write `\lvert` and `\vert`, not `|`, which splits the cell.

### Claims

Game mechanics are mostly reverse-engineered, and every patch can change them. A page is worth reading only while its claims are true, so:

- Trace every non-obvious claim to a source page. Mark your own reasoning as "Inference".
- Rank evidence as official patch notes > tested community code or data > player lore, and say which kind each claim rests on.
- Date anything a patch can change, and name the patch or the date it was read.
- When sources disagree, keep both with attribution, say which is better supported, and choose one for `tools/ballistics.py`. Don't silently overwrite.
- Compute every number on a page with `tools/ballistics.py`, and check it a second way (by hand, or against a limit the formula must respect) before writing it.
- When a claim turns out false, fix it in place, fix the code if the code uses it, and note the correction in `Log.md`.

## Workflows

### Query (the main use)

For "what ammo should I use against X", "how many hits to kill", "what are my odds" and similar:

1. Read `Start Here.md`, then [Hits to Kill](Mechanics/Hits%20to%20Kill.md) and the pages it depends on.
2. Fetch current ammo and armor stats from the tarkov.dev API ([tarkov.dev API](Sources/tarkov.dev%20API.md)). Never quote stats from memory. If the API is down, say so and ask for the stats instead of guessing.
3. Compute with `tools/ballistics.py`. Don't hand-derive the formulas again in the answer.
4. Answer with the numbers, the assumptions (zone, hit rate, durability, distance) and the model's limits. Cite pages by title, and keep the wiki's claims separate from general knowledge you add.
5. If the answer is a reusable synthesis, offer to file it as a page.

### Ingest

1. Read the whole source.
2. Write `Sources/<Title>.md` from `_templates/Source.md`, including its licence if it is code or text.
3. Fold it into the mechanic pages so each still reads as one current account. Flag contradictions. If a formula changes, update `tools/ballistics.py` and its self-checks in the same change.
4. Update `Start Here.md` (the table, and coverage if it changed), then append to `Log.md`.
5. Commit.

### Lint

1. Look for contradictions, claims without a source, broken links or image paths, leftover `[[wikilinks]]`, and pages missing from `Start Here.md`.
2. Re-check dated claims that are cheap to check: query the API, re-read a source at its latest commit.
3. Run `python3 tools/ballistics.py`.

Report how many claims you checked and how many were wrong.

## Git and logging

- `Log.md` entries look like `## [YYYY-MM-DD] <type> | <title>` with 1–3 bullets. Types: `ingest`, `query`, `edit`, `lint`, `bootstrap`.
- Make one commit per completed operation, with message `<type>: <title>`.
