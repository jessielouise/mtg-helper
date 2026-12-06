#!/usr/bin/env python3
"""Check a Commander (or 60-card) decklist against live Scryfall data.

Standard library only. Usage:
    python deck_check.py deck.txt
    python deck_check.py deck.txt --commander "Atraxa, Praetors' Voice"
    python deck_check.py deck.txt --format standard --json

Accepts the common export formats: "1 Sol Ring", "1x Sol Ring",
"1 Sol Ring (CMM) 400", "Sol Ring", section headers such as "Commander",
"Deck", "Sideboard", "// Commander", and the skill's own layout (commander
block, blank line, then the 99).

Reports: card count, cards Scryfall could not find, singleton and
color-identity violations, cards banned or not legal in the format,
Game Changers (with a bracket floor), mana curve, land count and total price.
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
    "User-Agent": "MTGHelperSkill/2.0",
    "Accept": "application/json",
    "Content-Type": "application/json",
}
SECTION_RE = re.compile(
    r"^(//\s*)?(commanders?|deck|mainboard|main|sideboard|maybeboard|companion|considering|tokens?)\s*:?\s*(\(\d+\))?$",
    re.I,
)
LINE_RE = re.compile(r"^(?:(\d+)\s*x?\s+)?(.+?)\s*$", re.I)
SET_SUFFIX_RE = re.compile(r"\s+\([A-Za-z0-9]{2,6}\)(\s+\S+)?(\s+\*[A-Z]+\*)?$")
SKIP_SECTIONS = {"sideboard", "maybeboard", "considering", "tokens", "token"}
WUBRG = "WUBRG"


def norm(name):
    name = re.sub(r"\s*/{1,2}\s*", " // ", name.strip().lower())
    return re.sub(r"\s+", " ", name)


def front_face(name):
    # The collection endpoint rejects full "A // B" names; the front face works.
    return re.split(r"\s*/{1,2}\s*", name.strip())[0]


def parse(text):
    """Return (commanders, main) as lists of (qty, name)."""
    commanders, main, blocks = [], [], [[]]
    section = None
    saw_header = False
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
        qty = int(lm.group(1) or 1)
        name = SET_SUFFIX_RE.sub("", lm.group(2)).replace("*F*", "").strip()
        entry = (qty, name)
        if section in SKIP_SECTIONS:
            continue
        if section and section.startswith("commander"):
            commanders.append(entry)
        else:
            main.append(entry)
        blocks[-1].append(entry)
    blocks = [b for b in blocks if b]
    # Skill layout: a first block of 1-2 single cards, then the rest.
    if not saw_header and not commanders and len(blocks) >= 2 and len(blocks[0]) <= 2:
        commanders = blocks[0]
        main = [e for b in blocks[1:] for e in b]
    return commanders, main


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


def is_basic_or_unlimited(card):
    text = (card.get("oracle_text") or "") + " ".join(
        f.get("oracle_text", "") for f in card.get("card_faces", [])
    )
    return "Basic" in card.get("type_line", "") or "any number of cards named" in text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("decklist", help="path to a decklist .txt file, or - for stdin")
    ap.add_argument("--commander", action="append", help="commander name (repeat for partners)")
    ap.add_argument("--format", default="commander", help="Scryfall legality key (default: commander)")
    ap.add_argument("--json", action="store_true", help="print a JSON report")
    args = ap.parse_args()

    text = sys.stdin.read() if args.decklist == "-" else open(args.decklist, encoding="utf-8-sig").read()
    commanders, main_deck = parse(text)
    if args.commander:
        cmd_keys = {norm(c) for c in args.commander}
        main_deck = [e for e in commanders + main_deck if norm(e[1]) not in cmd_keys]
        commanders = [(1, c) for c in args.commander]

    all_entries = commanders + main_deck
    by_name, not_found = fetch([n for _, n in all_entries])
    edh = args.format.lower() in ("commander", "duel", "oathbreaker", "brawl", "standardbrawl")

    def card(name):
        return by_name.get(norm(name)) or by_name.get(norm(front_face(name)))

    total = sum(q for q, _ in all_entries)
    identity = set()
    for _, n in commanders:
        c = card(n)
        if c:
            identity |= set(c.get("color_identity", []))

    counts = {}
    for q, n in all_entries:
        c = card(n)
        key = c["name"] if c else n
        counts[key] = counts.get(key, 0) + q

    singleton, off_identity, illegal, game_changers = [], [], [], []
    curve, lands, price, unpriced = {}, 0, 0.0, []
    for q, n in all_entries:
        c = card(n)
        if not c:
            continue
        status = c.get("legalities", {}).get(args.format.lower(), "unknown")
        if status not in ("legal", "restricted"):
            illegal.append(f"{c['name']} ({status.replace('_', ' ')})")
        if c.get("game_changer"):
            game_changers.append(c["name"])
        if edh and commanders and not set(c.get("color_identity", [])) <= identity:
            off_identity.append(f"{c['name']} ({''.join(c['color_identity'])})")
        if "Land" in c.get("type_line", "").split("//")[0]:
            lands += q
        else:
            mv = int(c.get("cmc", 0))
            bucket = "7+" if mv >= 7 else str(mv)
            curve[bucket] = curve.get(bucket, 0) + q
        usd = (c.get("prices") or {}).get("usd") or (c.get("prices") or {}).get("usd_foil")
        if usd:
            price += float(usd) * q
        else:
            unpriced.append(c["name"])

    limit = 1 if edh else 4
    for name, q in counts.items():
        c = card(name)
        if q > limit and not (c and is_basic_or_unlimited(c)):
            singleton.append(f"{name} x{q}")

    gc = sorted(set(game_changers))
    if not edh:
        floor = None
    elif len(gc) == 0:
        floor = "1-2 (no Game Changers; confirm by intent, combos and speed)"
    elif len(gc) <= 3:
        floor = "3 or higher (1-3 Game Changers)"
    else:
        floor = "4 or higher (4+ Game Changers)"

    expected = 100 if edh else None
    report = {
        "format": args.format,
        "commanders": [card(n)["name"] if card(n) else n for _, n in commanders],
        "color_identity": "".join(c for c in WUBRG if c in identity) or ("C" if commanders else None),
        "total_cards": total,
        "expected_cards": expected,
        "lands": lands,
        "curve": {k: curve[k] for k in sorted(curve, key=lambda x: 99 if x == "7+" else int(x))},
        "not_found": not_found,
        "singleton_violations": singleton,
        "color_identity_violations": off_identity,
        "not_legal": sorted(set(illegal)),
        "game_changers": gc,
        "bracket_floor": floor,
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
    out(f"Format: {args.format}")
    if commanders:
        out(f"Commander(s): {', '.join(report['commanders'])}  [identity: {report['color_identity']}]")
    elif edh:
        out("Commander: not detected (pass --commander \"Name\"); color identity not checked")
    count_note = "" if expected is None or total == expected else f"  <-- expected {expected}"
    out(f"Cards: {total}{count_note}")
    out(f"Lands: {lands}")
    out("Curve (non-land): " + "  ".join(f"{k}:{v}" for k, v in report["curve"].items()))
    out(f"Price (USD, cheapest printing Scryfall lists): ${report['price_usd']:.2f}"
        + (f"  ({len(report['unpriced'])} unpriced)" if report["unpriced"] else ""))
    sections = [
        ("Not found on Scryfall (typo?)", not_found),
        ("Over the copy limit", singleton),
        ("Outside the commander's color identity", off_identity),
        (f"Not legal in {args.format}", report["not_legal"]),
        (f"Game Changers ({len(gc)})", gc),
    ]
    for title, items in sections:
        if items:
            out(f"\n{title}:")
            for it in items:
                out(f"  - {it}")
    if floor:
        out(f"\nBracket floor from Game Changers: {floor}")
    problems = not_found or singleton or off_identity or report["not_legal"] or (expected and total != expected)
    out("\nNo legality problems found." if not problems else "\nSee the problems above.")


if __name__ == "__main__":
    main()
