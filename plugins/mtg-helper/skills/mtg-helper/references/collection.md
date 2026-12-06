# Collection / Inventory Tracking

The deliverable is almost always an `.xlsx`. If a spreadsheet or xlsx skill is
available, read it first; otherwise use openpyxl (or CSV if Python isn't
available).

## Standard collection schema

Columns (in order):
1. **Quantity** (int)
2. **Name**
3. **Set** (set code or name)
4. **Type** (e.g. "Creature — Elf Druid")
5. **Mana Value** (int)
6. **Color Identity** (e.g. "WUB", "C" for colorless)
7. **Rarity** (common/uncommon/rare/mythic)
8. **Foil** (Yes/No)
9. **Price USD** (optional — only if requested; pull from Scryfall `prices.usd`)

Add a header row (bold, frozen), enable autofilter, and if prices are included,
put a SUM total of Quantity×Price at the bottom.

## Enriching a bare card list

If the user gives just names/quantities, look the cards up to fill set, type,
mana value, color identity, rarity, and price.

- For **many cards (>1 handful)**, use Scryfall's collection endpoint:
  `POST https://api.scryfall.com/cards/collection` with a JSON body of up to 75
  identifiers like `{"identifiers":[{"name":"Sol Ring"},{"name":"Llanowar Elves"}]}`.
  Send `User-Agent`, `Accept: application/json` and
  `Content-Type: application/json` headers, and wait ~100 ms between batches.
  If POST isn't possible in this environment, fall back to per-card
  `cards/named?fuzzy=` fetches.
- Cards not found come back in a `not_found` array — surface these to the user as
  possible typos rather than silently dropping them.

## Useful views the user may want

- **By color identity** or **by type** — sort/group accordingly.
- **Deck candidates** — filter the collection to a commander's color identity
  (`color_identity` ⊆ commander's) to show what they already own for a deck.
- **Value summary** — total collection price, most valuable cards.

## Reading an uploaded collection file

If the user uploads a CSV/XLSX (e.g. exported from Moxfield, Archidekt,
Deckbox, ManaBox or Dragon Shield), inspect the headers first, map its columns
to the schema above, and proceed. These exports vary: some give a Scryfall ID
or set code + collector number, which is more exact than a name (the
collection endpoint accepts `{"id": ...}` and `{"set": ..., "collector_number": ...}`
identifiers too).

## Prices

Scryfall prices are a daily snapshot of TCGplayer market (USD), Cardmarket (EUR)
and Cardhoarder (MTGO tix). Say they're approximate, name the date if it
matters, and use the foil price for foils (`prices.usd_foil`).
