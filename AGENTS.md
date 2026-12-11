# tarkov-kb — agent schema

A knowledge base on Escape from Tarkov mechanics, written and maintained by LLM agents and readable in Obsidian. It follows Karpathy's "LLM wiki" pattern (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f). People add sources and ask questions. The agent reads the sources, writes and cross-links the pages, and answers from them, so knowledge builds up instead of being re-derived every session. Read this file before any operation.

## Scope

**In:** how the game's systems work, with the evidence behind each claim. It starts with ballistics: penetration, armor durability, damage, health and hits to kill. Other systems (recoil, ergonomics, medical, bleeds) are welcome under the same rules.

**Out:**
- Item stat tables. Stats change with patches and live in the tarkov.dev API; pages link to it and never copy a table of stats.
- Copyrighted text or code. Pages restate a formula or a fact in their own words and cite where it came from. Don't paste wiki prose or source code into this repository.
- Cheats, exploits and anything that breaks the game's rules.

## Layout

- `wiki/sources/`: one page per source: an official patch note, a community engine, an API schema, a test video. It says what the source is, where to find it (a permalink or commit hash), what it says, and where it disagrees with other sources.
- `wiki/concepts/`: one page per mechanic or how-to, as one current account resting on the source pages.
- `wiki/index.md` lists every page; `wiki/overview.md` maps what's covered and what's missing; `wiki/log.md` is the append-only history.
- `tools/ballistics.py`: the reference implementation of the formulas on the concept pages. It uses only the standard library, and `python3 tools/ballistics.py` runs its self-checks.

## Pages

Filenames are kebab-case `.md`, and the filename is the page id. Every page starts with frontmatter:

```yaml
---
type: source | concept
tags: [kebab-case, ...]
date: 2026-12-10       # source pages: the source's own date
updated: 2026-12-10    # concept pages: last substantive change
---
```

After the frontmatter come a `# Title`, a one-sentence lead, the body, and a `## Sources` section linking the source pages the page rests on. Cross-reference with `[[slug]]` wikilinks. Write math in LaTeX (`$...$`), which Obsidian renders.

### Claims

Game mechanics are mostly reverse-engineered, and every patch can change them. A page is worth reading only while its claims are true, so:

- Trace every non-obvious claim to a source page. Mark your own reasoning as "Inference: …".
- Rank evidence as official patch notes > tested community code or data > player lore. Say which kind each claim rests on.
- Date anything a patch can change, and name the patch or the date it was read.
- When sources disagree, keep both with attribution, say which is better supported, and choose one for `tools/ballistics.py`. Don't silently overwrite.
- When a claim turns out false, fix it in place, fix the code if the code uses it, and note the correction in the log.

## Workflows

### Query (the main use)

For "what ammo should I use against X", "how many hits to kill", "what are my odds" and similar:

1. Read `wiki/index.md`, then [[hits-to-kill]] and the concept pages it links.
2. Fetch current ammo and armor stats from the tarkov.dev API ([[tarkov-dev-api]]). Never quote stats from memory. If the API is down, say so and ask for the stats instead of guessing.
3. Compute with `tools/ballistics.py`. Don't hand-derive the formulas again in the answer.
4. Answer with the numbers, the assumptions (zone, hit rate, durability, distance) and the model's limits. Cite pages with `[[slug]]`. Keep the wiki's claims separate from general knowledge you add.
5. If the answer is a reusable synthesis, offer to file it as a concept page.

### Ingest

1. Read the whole source.
2. Write `wiki/sources/<slug>.md`: what it is, where it lives (a permalink), its licence if it is code or text, and what it says.
3. Fold it into the concept pages so each still reads as one current account. Flag contradictions. If a formula changes, update `tools/ballistics.py` and its self-checks in the same change.
4. Update `index.md`, and `overview.md` if coverage changed. Append to `log.md`.
5. Commit.

### Lint

1. Look for contradictions, claims without a source, and broken `[[links]]`.
2. Re-check dated claims that are cheap to check: query the API, re-read a source at its latest commit.
3. Run `python3 tools/ballistics.py`.

Report how many claims you checked and how many were wrong.

## Git and logging

- `log.md` entries look like `## [YYYY-MM-DD] <type> | <title>` with 1–3 bullets. Types: `ingest`, `query`, `edit`, `lint`, `bootstrap`.
- Make one commit per completed operation, with message `<type>: <title>`.
