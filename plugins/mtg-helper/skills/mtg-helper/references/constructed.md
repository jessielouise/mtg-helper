# 60-Card Constructed (Standard, Pioneer, Modern, Pauper, Arena, casual)

**Confirm the format, platform, power target and budget first** (SKILL.md
section 0). Then check every card's legality with Scryfall
(`legalities.<format>` or `f:<format>` in searches), never memory: bans and
Standard rotation change several times a year.

## The formats at a glance

| Format | Card pool | Feel | Notes |
|---|---|---|---|
| **Standard** | Recent sets; older ones rotate out | Most accessible competitive format | Check `/sets` and recent announcements for what's legal now |
| **Pioneer** | Return to Ravnica (2012) onward | Non-rotating, mid-power | |
| **Modern** | Eighth Edition (2003) onward, plus Modern Horizons | Fast, powerful, non-rotating | Expensive in paper |
| **Legacy / Vintage** | All cards | Highest power | Vintage restricts some cards to 1 copy |
| **Pauper** | Cards printed at common | Cheap, deep, competitive | `f:pauper` handles the "ever printed at common" rule |
| **Historic / Timeless / Alchemy** | Arena-only pools | Arena ladder and events | Alchemy has digital-only and rebalanced cards |
| **Casual / kitchen table** | Whatever the group allows | Fun first | Ask what the group's decks look like |

If the format isn't one of these (Premodern, Old School, Canadian Highlander,
Oathbreaker…), ask for or look up its rules before building.

## Deck skeleton

60 cards, up to 4 copies of anything except basics. Starting points by
archetype (adjust to the curve):

| Archetype | Lands | Curve tops out | Shape |
|---|---|---|---|
| **Aggro** | 20-22 | 3 | Many 1-2 drops, burn or pump to finish, little card draw |
| **Midrange** | 23-25 | 4-5 | Efficient threats + removal; wins by trading well |
| **Control** | 25-27 | 5-6 | Counters, removal, wipes, card draw, few finishers |
| **Ramp** | 25-27 (+ ramp) | 6+ | Accelerate, then land oversized threats |
| **Combo** | varies | varies | Pieces + tutors/draw + protection; consistency is everything |

Rules of thumb:
- **Play 4 copies of the cards you most want to draw**; 2-3 of situational
  cards; 1 only for legends or silver bullets.
- **Count your early plays.** A deck that does nothing until turn 3 loses to
  aggro. Most decks want at least 8-12 plays at 1-2 mana.
- **Every deck needs interaction** (removal, counters, discard) unless it's a
  goldfish combo or pure aggro, and should still have some answer to its worst
  matchups.
- **Mana**: 2 colors is the default; 3 only with good fixing. Count colored
  pips and size each color's sources so you can cast your 2-drops on turn 2
  (about 13+ sources of a color for a 1-drop of that color, ~10 for a
  splash).

## Best-of-1 versus Best-of-3 (Arena)

- **Bo1**: no sideboard, so build the main deck to beat the field. Favor
  proactive plans, flexible removal, and fewer narrow cards. Arena's Bo1 opening
  hand smoothing favors two-color, curve-focused decks.
- **Bo3**: build a focused main deck and a 15-card sideboard.

## Sideboarding (Bo3)

- The 15 should fix your **worst matchups** and handle **common threats in the
  current meta** (graveyard decks, artifacts, fliers, control, go-wide).
- For each matchup give a simple plan: **+ in / − out**, same number of cards,
  and why. Cut your weakest cards *for that matchup*, not your best cards.
- Don't change the deck's identity after sideboarding. Small swaps beat a
  different deck.

## Metagame

What's "good" depends on the current meta, which shifts with every set and ban.
Before calling a deck strong or building to beat the field, search the web for
recent results (MTGGoldfish metagame pages, MTGTop8, recent tournament
decklists) and say how recent your information is. For an FNM-level player,
a solid, well-tuned deck they enjoy beats a tier-1 list they can't afford or
pilot.

## Budget

- **Paper**: price each card (Scryfall `prices.usd`), give a total, and offer a
  budget version with the expensive cards swapped for close substitutes. Mana
  bases (dual lands) are usually the biggest cost; basics plus cheap duals is a
  fine start.
- **Arena**: count **wildcards by rarity** (mythic / rare / uncommon / common)
  using each card's `rarity` on Arena, and check `game:arena` so you never
  suggest a card that isn't on Arena. Rare lands eat wildcards fast; say so.
- **MTGO**: use `prices.tix`.

## Building a deck

1. Pick the archetype and colors with the player. If they bring a card or
   theme, start there.
2. Search for candidates: `f:<format> c<=<colors> o:"<text>"` (add
   `game:arena` or `usd<N`). For competitive play, compare with recent
   successful lists.
3. Fill the curve, add interaction, then the mana. Count sources per color.
4. Write a sideboard if they play Bo3.
5. Run `scripts/deck_check.py deck.txt --format <format>` and fix what it flags.
6. Deliver the `.txt` and a short summary: plan, key cards, how it wins, its
   good and bad matchups, price or wildcard cost, and upgrade paths.

## Reviewing a list

1. Run `deck_check.py` with the right `--format`. Lead with legality problems.
2. Check land count against the curve, early plays, interaction, and color
   sources.
3. Find the weakest few cards and suggest one-for-one swaps (out → in, price or
   wildcard cost, reason), sorted by impact.
4. If it's a known archetype, compare with recent lists and point out
   differences worth trying, while respecting the player's own choices.

## Casual 60-card

No ban list unless the group has one. Ask how strong their friends' decks are
and match that; a deck that's far stronger than the table isn't fun. Theme and
pet cards are welcome. Still apply the skeleton above so the deck actually
works.
