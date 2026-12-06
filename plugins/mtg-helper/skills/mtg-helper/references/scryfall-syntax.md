# Scryfall Search Syntax (quick reference)

Base: `https://api.scryfall.com/cards/search?q=<url-encoded query>`
Returns JSON List: `data` array (175/page), `has_more`, `next_page`.
Note: this API does NOT auto-correct spelling and is stricter than the website.

## Common operators

| Operator | Meaning | Example |
|---|---|---|
| `c:` | color | `c:rg` (red-green), `c:colorless` |
| `id:` / `id<=` | color identity (Commander legality) | `id:wub`, `id<=gw` |
| `t:` | type/subtype | `t:dragon`, `t:legendary t:creature` |
| `o:` | oracle text contains | `o:"draw a card"`, `o:trample` |
| `mv:` `mv<=` `mv>=` | mana value | `mv<=3`, `mv=0` |
| `pow:` `tou:` | power / toughness | `pow>=5` |
| `r:` | rarity | `r:mythic`, `r>=rare` |
| `f:` | format legality | `f:commander`, `f:pauper` |
| `is:` | special quality | `is:commander`, `is:dfc`, `is:reserved` |
| `set:` / `s:` | set code | `set:khm` |
| `usd<` `usd>` | price in USD | `usd<2` |
| `a:` | artist | `a:"rebecca guay"` |
| `is:gamechanger` | on the Commander Game Changers list | `id<=ub is:gamechanger` |
| `banned:` / `legal:` | banned / legal in a format | `banned:commander` |
| `game:` | available on a platform | `game:arena`, `game:mtgo` |
| `otag:` | Scryfall community function tags | `otag:ramp`, `otag:removal`, `otag:card-draw` |
| `kw:` | keyword ability | `kw:flying` |
| `prefer:` | which printing to return | `prefer:oldest`, `prefer:usd-low` |

## Combining

- Space = AND: `t:creature c:g mv<=2`
- `or`: `t:goblin or t:elf`
- `-` negates: `t:creature -c:w`
- Parentheses group: `(t:goblin or t:elf) c:r`
- Quotes for multi-word/exact text: `o:"whenever a creature dies"`

## Sorting

Add `&order=` : `cmc`, `power`, `usd`, `name`, `released`, `edhrec` (popularity).
Add `&dir=asc|desc`.

## Examples

- Cheap green ramp creatures for Commander:
  `t:creature c:g o:"add" mv<=2 f:commander&order=edhrec`
- Budget board wipes:
  `o:"destroy all creatures" usd<3&order=usd`
- All cards in a Bant commander's identity:
  `id<=gwu&order=edhrec`
- Budget removal for a Golgari deck, Bracket 2 safe:
  `id<=bg otag:removal -is:gamechanger usd<1 f:commander&order=edhrec`
- Every Game Changer a Simic deck could run: `id<=ug is:gamechanger`
- Pioneer-legal red 1-drop creatures: `f:pioneer c:r t:creature mv=1`
- Arena-available Standard counterspells, cheapest wildcards first:
  `f:standard game:arena o:"counter target" r<=uncommon`
- Pauper removal: `f:pauper otag:removal&order=edhrec`
- Cards rotating or newly legal: check `GET /sets` for release dates and
  `f:standard` for the current pool rather than relying on memory.

URL-encode spaces as `+` or `%20` and quotes as `%22` when fetching.
