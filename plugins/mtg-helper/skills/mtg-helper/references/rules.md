# Rules & Card Interactions

## Method

1. **Get exact oracle text.** Card interactions hinge on precise wording, which
   your memory often gets wrong. Fetch each involved card from Scryfall
   (`cards/named?fuzzy=`) and reason from the real `oracle_text`.
2. **Check official rulings.** Many cards have specific Gatherer rulings; fetch
   the card's `rulings_uri` for edge cases (layers, replacement effects, timing).
3. Reason step by step through the interaction, then give a clear verdict.

## Concepts that trip people up (reason carefully, cite oracle text)

- **The stack & priority**: spells/abilities resolve last-in-first-out; both
  players get priority before resolution. Responses go on top.
- **State-based actions**: checked constantly (0 toughness dies, 0 life loses,
  legend rule, etc.) — they don't use the stack.
- **Replacement effects** (e.g. "enters with", "if it would die, instead…")
  don't use the stack and modify events as they happen.
- **Layers** for continuous effects (copy → control → text → type → color →
  abilities → power/toughness). Order matters for P/T and type-changing combos.
- **Triggered ("when/whenever/at") vs activated (cost: effect) vs static**
  abilities — only triggered and activated use the stack.
- **"May" vs mandatory**, **targets locked on cast**, **intervening "if"**.

## Commander-specific rules

- **Commander damage**: 21 combat damage from a single commander eliminates a
  player (tracked per commander).
- **Command zone**: a commander can be cast from there; each time it's cast from
  the command zone after the first, it costs **{2} more** (commander tax).
- **Color identity** governs deck legality (see deckbuilding.md).
- **Singleton**, **100-card**, **40 starting life** (multiplayer).

## Honesty

If a ruling is genuinely ambiguous or depends on a recent rules update, say so
and point to the comprehensive rules / a judge rather than inventing certainty.
Rules updates happen with new set releases — if the interaction involves a very
new mechanic, consider a web search for the current ruling.
