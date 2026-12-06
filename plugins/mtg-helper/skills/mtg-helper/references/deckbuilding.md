# Commander Deckbuilding, Reviews and Upgrades

For 60-card formats (Standard, Pioneer, Modern, Pauper, Arena, casual), read
`references/constructed.md` instead.

**Confirm the bracket and budget first** (SKILL.md section 0,
`references/brackets.md`). Bracket changes *which* cards belong; budget changes
*which versions*.

## Commander deck template (100 cards)

A reliable starting split; adjust it to the strategy:

| Slot | Count | Notes |
|---|---|---|
| Commander | 1 (2 for partners) | |
| Lands | 36-38 | 33-35 only with lots of cheap ramp or a low curve |
| Ramp | ~10 | Rocks, dorks, land ramp; match the commander's colors |
| Card draw / advantage | ~10 | Repeatable sources beat one-shots |
| Targeted removal | ~8 | Include answers to artifacts and enchantments |
| Board wipes | 2-4 | Fewer in creature-heavy decks; consider one-sided ones |
| Theme, payoffs, win conditions | ~30 | |

Cards overlap (a creature can be ramp and payoff), so these are guides, not
quotas. Always ask **"how does this deck actually win?"** and make sure at least
two or three cards answer it.

## Building a new deck

1. Fetch the commander from Scryfall. Note `color_identity`, cost and ability.
2. Settle the strategy (tokens, +1/+1 counters, aristocrats, spellslinger,
   voltron, lands, group hug…). Ask if unclear.
3. Find candidates with searches like
   `id<=<colors> f:commander o:"<theme text>" order=edhrec`, adding `usd<N` for
   budget and `-is:gamechanger` for Brackets 1-2.
4. Mana first: lands and ramp scaled to the curve. Then interaction, then card
   advantage, then payoffs.
5. Run `scripts/deck_check.py` and fix everything it flags.
6. Deliver the `.txt` and a short summary (plan, key cards, bracket and why,
   price, upgrade and downgrade swaps).

## Reviewing a player's list

When someone pastes a deck and asks "how's this?" or "what should I cut?":

1. Run `scripts/deck_check.py` on it. Lead with any legality problems.
2. Count each role against the template above. The most common problems, in
   order: too few lands, too little ramp, too little draw, too little removal,
   too many 6+ drops, no clear way to win.
3. Find the **weakest 5-10 cards**: off-plan, overcosted, or strictly worse
   than an option at the same price. Explain each cut briefly.
4. Suggest **one-for-one swaps** (out → in, with price), sorted by impact. Keep
   suggestions inside the player's bracket and budget; don't quietly push them
   up a bracket.
5. Keep what they clearly love. Pet cards are part of the deck.

## Upgrading a precon

Precons are usually Bracket 2 with a weak mana base and some filler.

1. Ask the budget (common asks: $25, $50, $100) and whether they want to stay
   at Bracket 2 or move to 3.
2. Fix lands and ramp first (taplands out, untapped duals in), then add
   cheap interaction and draw, then sharpen the theme.
3. Give an ordered list of swaps (out → in, price, why) so they can stop at any
   point. Show the running total.
4. Re-run `deck_check.py` and say if the deck crossed into another bracket.

## Mana curve

For a 36-38 land Commander deck, weight the curve toward 2-4 mana and taper
above 5. Many 6+ drops mean clunky starts. Show the curve the script prints as
a small text histogram, and offer an .xlsx if they want to keep it.

## Color requirements

Count colored pips per color. Lean the basics and ramp toward the colors with
the most early pips. In 3+ color decks, cut colorless utility lands before
cutting fixing.

## Budget tiers

- **Budget (~$50-100)**: basics, cheap duals and taplands, Sol Ring, Arcane
  Signet, Command Tower. Fits Bracket 1-2.
- **Mid (~$150-300)**: a real dual-land base, key rares, a few premium pieces.
  Fits Bracket 2-3.
- **High / no limit**: fetches, original duals, fast mana, the best of
  everything. Bracket 3-5.

When you suggest an expensive staple, name a cheaper substitute and both
prices (Scryfall `prices.usd`; find cheap options with `usd<N`). Say prices are
approximate and move over time.

## Using the player's collection

If they share a collection, build from it first: filter to the commander's
color identity, use what they own, and list purchases separately with prices
so they see exactly what to buy.

## Brawl

Arena's Brawl uses the same approach with a smaller pool: check
`legalities.brawl` (100 cards) or `legalities.standardbrawl` (60 cards), keep
to `game:arena`, and budget in wildcards. Run the script with
`--format brawl` or `--format standardbrawl`.
