# MTG Helper

A Claude skill for Magic: The Gathering players, in whatever format you play:
Commander, Standard, Pioneer, Modern, Legacy, Pauper, MTG Arena (Bo1, Bo3,
Historic, Brawl), draft and sealed, or kitchen-table casual.

- **Builds decks to you.** It asks your format, how competitive you want to be
  (or your Commander bracket), your budget in dollars or Arena wildcards, and
  your playstyle first, then builds to those.
- **Reviews and upgrades decks.** Paste a list or a precon and get legality
  checks, ranked out → in swaps with prices, sideboard plans for Bo3, and
  bracket estimates for Commander.
- **Uses real card data.** Every card is checked against
  [Scryfall](https://scryfall.com): legality, bans, Arena availability, prices
  and the Commander Game Changers list. It looks up the current metagame
  instead of guessing.
- **Also covers** draft picks and sealed pools, rules and card interactions,
  and collection spreadsheets.
- **Gives you files.** Decklists in `.txt` format that import into Arena,
  MTGO, Moxfield and Archidekt; collections and analyses as `.xlsx`.

Try: *"Build me a budget Pioneer deck"*, *"Mono-red for Arena Bo1, under 8
rare wildcards"*, *"How should I sideboard against control?"*, *"Build a
Bracket 3 Prosper deck under $150"*, *"What bracket is this list?"*, *"P1P1,
which one?"*, *"How does Blood Moon interact with Urza's Saga?"*

## Install

**Claude Code / Claude desktop app (as a plugin)**:

```
/plugin marketplace add jessielouise/mtg-helper
/plugin install mtg-helper@mtg-helper
```

**Claude.ai (as a skill)**: download
[`mtg-helper-skill.zip`](https://github.com/jessielouise/mtg-helper/releases/latest/download/mtg-helper-skill.zip),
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
  references/               constructed formats, Commander deckbuilding and brackets,
                            drafting, rules, collections, Scryfall syntax
```

`deck_check.py` also works on its own:

```
python deck_check.py my_deck.txt --format pioneer
python deck_check.py my_deck.txt --format historic --arena
python deck_check.py my_deck.txt --format commander
```

## Notes

Card data and prices come from Scryfall. Magic: The Gathering is © Wizards of
the Coast; this is an unofficial fan project, not affiliated with or endorsed
by Wizards. Licensed MIT.
