# Commander Brackets (power-level calibration)

Wizards of the Coast's official 5-bracket system (launched February 2025 as a
beta and revised every few months). It replaced the vague "what power level,
1-10?" question with named tiers anchored to the **Game Changers** list. Use
brackets as the spine of every Commander conversation: learn the target
bracket, then build to it.

> **The details change.** The bracket names and spirit are stable, but the Game
> Changers list and the fine print get revised (the list was 40 cards at launch
> and 53 in late 2026). Never trust a remembered list: Scryfall's
> `is:gamechanger` search and each card's `game_changer` field are live, and
> `scripts/deck_check.py` uses them. If a rule below matters a lot (a
> tournament, a disputed table), check WotC's current Commander Brackets
> article and say it may have changed.

## The five brackets

| # | Name | Feel | Game Changers | Usual limits | Typical game |
|---|---|---|---|---|---|
| 1 | **Exhibition** | Theme over winning ("all Horses") | 0 | No 2-card infinite combos, mass land denial or extra-turn cards | 9+ turns |
| 2 | **Core** | Baseline; around a modern precon | 0 | No intentional 2-card infinites or mass land denial; few extra turns | 8+ turns |
| 3 | **Upgraded** | Tuned but fair; where many regulars play | up to 3 | No early (before ~turn 6) 2-card infinites; no mass land denial; extra turns not chained | 6+ turns |
| 4 | **Optimized** | High power, best version of the deck | any | Fast mana, tutors, compact combos, stax and land denial all allowed | 4+ turns |
| 5 | **cEDH** | Competitive, built against the cEDH meta | any | Anything legal | any turn |

**Intent is the North Star.** A deck can follow a bracket's card rules and
still play far above it. Judge what the deck is *trying* to do and how fast
and how consistently it wins, not just its card list.

## Game Changers

Cards WotC flags as game-warping: runaway value engines, free interaction, the
strongest tutors and fast mana, and some oppressive commanders. Examples that
have been on the list: Rhystic Study, Smothering Tithe, Cyclonic Rift, Demonic
Tutor, The One Ring, Thassa's Oracle. They are **legal**; the count signals the
bracket. Banned cards (check `legalities.commander`) are a separate matter.

## Assigning a bracket to a decklist

Work top-down, and run `scripts/deck_check.py` for the Game Changer count:

1. **Game Changers**: 0 → Bracket 1-2; 1-3 → 3 or more; 4+ → 4 or more.
2. **Mass land denial**, chained extra turns, or a **cheap 2-card infinite
   combo** → at least Bracket 4. Name the combo you found.
3. Then weigh **fast mana, tutor density, cheap interaction and how early it
   can win** to separate 1 from 2 and to sanity-check 3 against 4.
4. **When unsure, go up a bracket.** Overstating power is kinder to a table
   than stomping it.

Give the bracket *and the evidence* (Game Changers, combos, speed) so the
player can explain it at their table in one sentence.

## Building to a target bracket

- **Bracket 1-2**: no Game Changers, no infinite combos, generous lands and
  ramp, lean into the theme. Budget-friendly by default. Wins through combat
  and value, slowly.
- **Bracket 3**: up to 3 Game Changers that most help the plan, a tight curve,
  efficient interaction. A late, clunky combo finish is fine; a cheap early
  infinite is not.
- **Bracket 4**: optimize freely: fast mana, the best tutors, compact combo
  lines, stax if wanted. Consistency and speed are the goal.
- **Bracket 5**: only on request. Build around the current cEDH meta and
  suggest the player compare with recent tournament lists, since it moves fast.

## Power inside a bracket

Brackets are wide. Inside one, describe the deck's speed (turn it usually
threatens to win), resilience (how it recovers from a wipe) and interaction
count, so "a strong 3" and "a soft 3" mean something concrete.
