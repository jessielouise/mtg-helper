#!/usr/bin/env python3
"""Check a Magic: The Gathering decklist against live Scryfall data.

Standard library only. Usage:
    python deck_check.py deck.txt --format commander
    python deck_check.py deck.txt --format commander --commander "Tymna the Weaver" --commander "Kraum, Ludevic's Opus"
    python deck_check.py deck.txt --format pioneer
    python deck_check.py deck.txt --format historic --arena
    python deck_check.py pool.txt --format limited
    python deck_check.py deck.txt --format modern --json

--format is any Scryfall legality key (standard, pioneer, modern, legacy,
vintage, pauper, historic, timeless, alchemy, commander, brawl,
standardbrawl, oathbreaker, paupercommander, premodern, ...) or "limited"
(draft/sealed: no ban list, 40-card minimum).

Accepts common export layouts: "4 Lightning Bolt", "4x Lightning Bolt",
"4 Lightning Bolt (2X2) 117", bare names, headers such as "Commander",
"Deck", "Sideboard", "Companion", "// Sideboard", MTGO-style main/blank
line/sideboard, and Commander lists as commander, blank line, the 99.

Reports: deck and sideboard size, cards Scryfall could not find, copy-limit
problems, cards banned or not legal, color identity (Commander-style formats),
Game Changers and a bracket floor (Commander), colors, mana curve, lands,
price, and with --arena, cards missing from Arena and wildcards by rarity.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://api.scryfall.com/cards/collection"
HEADERS = {
    "User-Agent": "MTGHelperSkill/2.1",
    "Accept": "application/json",
    "Content-Type": "application/json",
}
SECTION_RE = re.compile(
    r"^(//\s*)?(commanders?|deck|mainboard|main deck|main|sideboard|side|maybeboard|"
    r"companion|considering|tokens?|about)\s*:?\s*(\(\d+\))?$",
    re.I,
)
LINE_RE = re.compile(r"^(?:(\d+)\s*x?\s+)?(.+?)\s*$", re.I)
SET_SUFFIX_RE = re.compile(r"\s+\([A-Za-z0-9]{2,6}\)(\s+\S+)?(\s+\*[A-Z]+\*)?$")
SKIP_SECTIONS = {"maybeboard", "considering", "tokens", "token", "about"}
WUBRG = "WUBRG"

# size: deck size; exact: must equal size (else minimum); copies: per-card
# limit (None = unlimited); side: max sideboard (None = unlimited, 0 = none);
# identity: commander color identity applies; legality: check Scryfall.
SINGLETON_100 = dict(size=100, exact=True, copies=1, side=0, identity=True, legality=True)
FORMATS = {
    "commander": SINGLETON_100,
    "duel": SINGLETON_100,
    "brawl": SINGLETON_100,
    "competitivebrawl": SINGLETON_100,
    "paupercommander": SINGLETON_100,
    "predh": SINGLETON_100,
    "standardbrawl": dict(SINGLETON_100, size=60),
    "oathbreaker": dict(SINGLETON_100, size=60),
    "limited": dict(size=40, exact=False, copies=None, side=None, identity=False, legality=False),
}
CONSTRUCTED = dict(size=60, exact=False, copies=4, side=15, identity=False, legality=True)
ALIASES = {"edh": "commander", "draft": "limited", "sealed": "limited", "historicbrawl": "brawl"}
ARENA_FORMATS = {"historic", "timeless", "alchemy", "brawl", "standardbrawl", "competitivebrawl"}


def norm(name):
    name = re.sub(r"\s*/{1,2}\s*", " // ", name.strip().lower())
    return re.sub(r"\s+", " ", name)


def front_face(name):
    # The collection endpoint rejects full "A // B" names; the front face works.
    return re.split(r"\s*/{1,2}\s*", name.strip())[0]


def parse(text, commander_style):
    """Return (commanders, main, side) as lists of (qty, name)."""
    commanders, main, side, blocks = [], [], [], [[]]
    section, saw_header = None, False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            if blocks[-1]:
                blocks.append([])
            continue
        m = SECTION_RE.match(line)
        if m:
            saw_header = True
            section = m.group(2).lower()
            continue
        if line.startswith("#") or line.startswith("//"):
            continue
        lm = LINE_RE.match(line)
        name = SET_SUFFIX_RE.sub("", lm.group(2)).replace("*F*", "").strip()
        entry = (int(lm.group(1) or 1), name)
        if section in SKIP_SECTIONS:  # includes Arena's "About / Name ..." block
            continue
        if section and section.startswith("commander"):
            commanders.append(entry)
        elif section in ("sideboard", "side", "companion"):
            side.append(entry)
        else:
            main.append(entry)
        blocks[-1].append(entry)
    blocks = [b for b in blocks if b]
    if not saw_header and len(blocks) >= 2:
        if commander_style and len(blocks[0]) <= 2:
            # Commander block, blank line, then the rest.
            commanders = blocks[0]
            main = [e for b in blocks[1:] for e in b]
        elif not commander_style and sum(q for q, _ in blocks[-1]) <= 15:
            # MTGO style: main deck, blank line, sideboard (15 cards or fewer).
            main = [e for b in blocks[:-1] for e in b]
            side = blocks[-1]
    return commanders, main, side


def fetch(names):
    """Look up unique names in batches of 75. Returns (by_name, not_found)."""
    by_name, not_found = {}, []
    names = list(dict.fromkeys(front_face(n) for n in names))
    for i in range(0, len(names), 75):
        batch = names[i:i + 75]
        body = json.dumps({"identifiers": [{"name": n} for n in batch]}).encode()
        req = urllib.request.Request(API, data=body, headers=HEADERS, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
        except urllib.error.HTTPError as e:
            sys.exit(f"Scryfall returned HTTP {e.code}: {e.read()[:300]!r}")
        except urllib.error.URLError as e:
            sys.exit(
                f"Could not reach api.scryfall.com ({e.reason}). If this environment "
                "restricts network access, allow that domain and try again."
            )
        for card in data.get("data", []):
            keys = {norm(card["name"])}
            for face in card.get("card_faces", []):
                keys.add(norm(face["name"]))
            for k in keys:
                by_name[k] = card
        not_found += [nf.get("name", str(nf)) for nf in data.get("not_found", [])]
        time.sleep(0.1)  # Scryfall asks for 50-100 ms between requests
    return by_name, not_found


def is_unlimited(card):
    text = (card.get("oracle_text") or "") + " ".join(
        f.get("oracle_text", "") for f in card.get("card_faces", [])
    )
    return "Basic" in card.get("type_line", "") or "any number of cards named" in text


def is_land(card):
    return "Land" in card.get("type_line", "").split("//")[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decklist", help="path to a decklist .txt file, or - for stdin")
    ap.add_argument("--format", default="commander", help="Scryfall legality key or 'limited' (default: commander)")
    ap.add_argument("--commander", action="append", help="commander name (repeat for partners)")
    ap.add_argument("--arena", action="store_true", help="check Arena availability and count wildcards")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args()

    fmt = ALIASES.get(args.format.lower(), args.format.lower())
    rules = FORMATS.get(fmt, CONSTRUCTED)
    arena = args.arena or fmt in ARENA_FORMATS
    commander_style = rules["identity"]

    text = sys.stdin.read() if args.decklist == "-" else open(args.decklist, encoding="utf-8-sig").read()
    commanders, main_deck, side = parse(text, commander_style)
    if args.commander:
        keys = {norm(c) for c in args.commander}
        main_deck = [e for e in commanders + main_deck if norm(e[1]) not in keys]
        commanders = [(1, c) for c in args.commander]
    if not commander_style:
        main_deck = commanders + main_deck
        commanders = []

    deck = commanders + main_deck
    by_name, not_found = fetch([n for _, n in deck + side])

    def card(name):
        return by_name.get(norm(name)) or by_name.get(norm(front_face(name)))

    deck_size = sum(q for q, _ in deck)
    side_size = sum(q for q, _ in side)
    identity = set()
    for _, n in commanders:
        c = card(n)
        if c:
            identity |= set(c.get("color_identity", []))

    # Copy limits count main deck and sideboard together.
    counts = {}
    for q, n in deck + side:
        c = card(n)
        key = c["name"] if c else n
        counts[key] = counts.get(key, 0) + q

    over_limit, off_identity, illegal, game_changers, not_on_arena = [], [], [], [], []
    for name, q in counts.items():
        c = card(name)
        if not c or is_unlimited(c):
            continue
        status = c.get("legalities", {}).get(fmt)
        limit = 1 if status == "restricted" else rules["copies"]
        if limit is not None and q > limit:
            note = " (restricted)" if status == "restricted" else ""
            over_limit.append(f"{name} x{q}, limit {limit}{note}")

    curve, colors, lands, price, unpriced = {}, set(), 0, 0.0, []
    wildcards = {"mythic": 0, "rare": 0, "uncommon": 0, "common": 0}
    for where, entries in (("main", deck), ("side", side)):
        for q, n in entries:
            c = card(n)
            if not c:
                continue
            if rules["legality"]:
                status = c.get("legalities", {}).get(fmt, "unknown")
                if status not in ("legal", "restricted"):
                    illegal.append(f"{c['name']} ({status.replace('_', ' ')})")
            if fmt == "commander" and c.get("game_changer"):
                game_changers.append(c["name"])
            if commander_style and commanders and not set(c.get("color_identity", [])) <= identity:
                off_identity.append(f"{c['name']} ({''.join(c['color_identity']) or 'C'})")
            if arena:
                if "arena" not in c.get("games", []):
                    not_on_arena.append(c["name"])
                elif not is_unlimited(c) and c.get("rarity") in wildcards:
                    wildcards[c["rarity"]] += q
            prices = c.get("prices") or {}
            usd = prices.get("usd") or prices.get("usd_foil")
            if usd:
                price += float(usd) * q
            else:
                unpriced.append(c["name"])
            if where != "main":
                continue
            if is_land(c):
                lands += q
            else:
                colors |= set(c.get("colors") or [])
                mv = int(c.get("cmc", 0))
                bucket = "7+" if mv >= 7 else str(mv)
                curve[bucket] = curve.get(bucket, 0) + q

    size_problem = None
    if rules["exact"] and deck_size != rules["size"]:
        size_problem = f"deck has {deck_size} cards; {fmt} needs exactly {rules['size']}"
    elif not rules["exact"] and deck_size < rules["size"]:
        size_problem = f"deck has {deck_size} cards; {fmt} needs at least {rules['size']}"
    side_problem = None
    if rules["side"] == 0 and side_size and not commander_style:
        side_problem = f"{fmt} has no sideboard"
    elif rules["side"] and side_size > rules["side"]:
        side_problem = f"sideboard has {side_size} cards; limit is {rules['side']}"

    gc = sorted(set(game_changers))
    floor = None
    if fmt == "commander":
        if not gc:
            floor = "1-2 (no Game Changers; confirm by intent, combos and speed)"
        elif len(gc) <= 3:
            floor = "3 or higher (1-3 Game Changers)"
        else:
            floor = "4 or higher (4+ Game Changers)"

    report = {
        "format": fmt,
        "deck_cards": deck_size,
        "sideboard_cards": side_size,
        "size_problem": size_problem,
        "sideboard_problem": side_problem,
        "commanders": [card(n)["name"] if card(n) else n for _, n in commanders],
        "color_identity": ("".join(c for c in WUBRG if c in identity) or "C") if commanders else None,
        "colors": "".join(c for c in WUBRG if c in colors) or "C",
        "lands": lands,
        "curve": {k: curve[k] for k in sorted(curve, key=lambda x: 99 if x == "7+" else int(x))},
        "not_found": not_found,
        "over_copy_limit": over_limit,
        "color_identity_violations": off_identity,
        "not_legal": sorted(set(illegal)),
        "game_changers": gc,
        "bracket_floor": floor,
        "not_on_arena": sorted(set(not_on_arena)) if arena else None,
        "wildcards": wildcards if arena else None,
        "price_usd": round(price, 2),
        "unpriced": sorted(set(unpriced)),
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    out = print
    out(f"Format: {fmt}")
    if commanders:
        out(f"Commander(s): {', '.join(report['commanders'])}  [identity: {report['color_identity']}]")
    elif commander_style:
        out("Commander: not detected (pass --commander \"Name\"); color identity not checked")
    out(f"Deck: {deck_size} cards" + (f"   Sideboard: {side_size}" if side_size else ""))
    out(f"Colors: {report['colors']}   Lands: {lands}")
    out("Curve (non-land): " + "  ".join(f"{k}:{v}" for k, v in report["curve"].items()))
    out(f"Price (USD, cheapest printing Scryfall lists): ${report['price_usd']:.2f}"
        + (f"  ({len(report['unpriced'])} unpriced)" if report["unpriced"] else ""))
    if arena:
        out("Arena wildcards (cards in list, by rarity): "
            + "  ".join(f"{k}:{v}" for k, v in wildcards.items()))
    sections = [
        ("Deck size", [size_problem] if size_problem else []),
        ("Sideboard", [side_problem] if side_problem else []),
        ("Not found on Scryfall (typo?)", not_found),
        ("Over the copy limit", over_limit),
        ("Outside the commander's color identity", off_identity),
        (f"Not legal in {fmt}", report["not_legal"]),
        ("Not available on Arena", report["not_on_arena"] or []),
        (f"Game Changers ({len(gc)})", gc),
    ]
    for title, items in sections:
        if items:
            out(f"\n{title}:")
            for it in items:
                out(f"  - {it}")
    if floor:
        out(f"\nBracket floor from Game Changers: {floor}")
    problems = (size_problem or side_problem or not_found or over_limit or off_identity
                or report["not_legal"] or report["not_on_arena"])
    out("\nNo legality problems found." if not problems else "\nSee the problems above.")


if __name__ == "__main__":
    main()
