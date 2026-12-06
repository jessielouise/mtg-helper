# MTG Helper

A Claude skill for Magic: The Gathering players, centered on Commander (EDH).

- **Builds decks to your table.** It asks your bracket (1-5), budget and
  playstyle first, then builds to them instead of a one-size-fits-all list.
- **Reviews and upgrades decks.** Paste a list or a precon and get legality
  checks, a bracket estimate with reasons, and ranked out → in swaps with
  prices.
- **Uses real card data.** Every card is checked against
  [Scryfall](https://scryfall.com), including the live Game Changers list, so
  it doesn't invent costs or oracle text.
- **Also covers** draft picks and sealed pools, rules and card interactions,
  and collection spreadsheets.
- **Gives you files.** Decklists in `.txt` format that import into Moxfield,
  Archidekt, Arena and MTGO; collections and analyses as `.xlsx`.

Try: *"Build me a Bracket 3 Prosper deck under $150"*, *"What bracket is this
list?"*, *"Upgrade the Bloomburrow Squirrel precon for $40"*, *"P1P1, which
one?"*, *"How does Blood Moon interact with Urza's Saga?"*

## Install

**Claude Code / Claude desktop app (as a plugin)**:

```
/plugin marketplace add jessielouise/mtg-helper
/plugin install mtg-helper@mtg-helper
```

**Claude.ai (as a skill)**: download
[`mtg-helper-skill.zip`](https://github.com/jessielouise/mtg-helper/raw/main/mtg-helper-skill.zip),
then Settings → Capabilities → Skills → Upload skill.

**Any setup**: copy `plugins/mtg-helper/skills/mtg-helper/` into
`~/.claude/skills/`.

## Network access

The skill fetches card data from `api.scryfall.com`. If your environment
limits network access (for example Claude.ai's code execution allowlist), add
that domain. Without it the skill still works but falls back to web search and
marks card details as unverified.

## What's inside

```
skills/mtg-helper/
  SKILL.md                  how Claude should approach Magic requests
  scripts/deck_check.py     checks a decklist against Scryfall (Python 3, no installs)
  references/               brackets, deckbuilding, drafting, rules, collections, Scryfall syntax
```

`deck_check.py` also works on its own:

```
python deck_check.py my_deck.txt
```

## Notes

Card data and prices come from Scryfall. Magic: The Gathering is © Wizards of
the Coast; this is an unofficial fan project, not affiliated with or endorsed
by Wizards. Licensed MIT.
