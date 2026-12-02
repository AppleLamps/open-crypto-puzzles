#!/usr/bin/env python3
"""
build_index.py -- generate the machine-readable index and the generated README tables.

Purpose:
    Walk every <tier>/<slug>/puzzle.json plus archive/dead-ends/rows.json, concatenate them into
    the root puzzles.json, and rewrite the generated table blocks (between
    <!-- generated:start --> and <!-- generated:end -->) in the root README.md and in each
    tier's README.md. Also updates the open/watch totals on the front page.

Usage (run from the repository root):
    python3 tools/build_index.py            # write puzzles.json and rewrite generated blocks
    python3 tools/build_index.py --check     # exit 1 if regenerating would change any file

Input:
    <tier-folder>/<slug>/puzzle.json for every puzzle folder.
    archive/dead-ends/rows.json for dead ends that have no folder of their own.

Output:
    puzzles.json at the repository root.
    The generated block of README.md at the repository root.
    The generated block of README.md in each tier folder.
"""

import argparse
import json
import os
import sys
from decimal import Decimal

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# SOL: CoinGecko historical USD quote for the same date; evidence is linked in
# 3-small-prizes/solana-puzzles-4/data/evidence-2026-10-01.json.
PRICE_SNAPSHOT = {"date": "2026-08-16", "BTC": 63000, "ETH": 1880, "AR": 1.81, "LTC": 54, "SOL": 75.27983398665542}

TIERS = [
    ("1-big-prizes", "big"),
    ("2-mid-prizes", "mid"),
    ("3-small-prizes", "small"),
    ("4-solved", "solved"),
    ("archive/dead-ends", "dead-end"),
]

GENERATED_START = "<!-- generated:start -->"
TOTALS_START = "<!-- totals:start -->"
TOTALS_END = "<!-- totals:end -->"
GENERATED_END = "<!-- generated:end -->"

BIG_MID_SMALL_HEADER = "| Puzzle | Prize | USD | Chain | Type | What remains | Escrow checked | Status |\n|---|---|---|---|---|---|---|---|"
SOLVED_HEADER = "| Puzzle | Cashed | Payout tx | Date | Series lesson |\n|---|---|---|---|---|"
DEAD_END_HEADER = "| Puzzle | Announced | Why | Verified | Lesson |\n|---|---|---|---|---|"


def load_puzzles():
    """Return the list of every puzzle manifest, folder-based and row-only, each with a
    "folder" key (a relative path, or None for row-only dead ends)."""
    puzzles = []
    for folder_prefix, _tier in TIERS:
        tier_dir = os.path.join(REPO_ROOT, folder_prefix)
        if not os.path.isdir(tier_dir):
            continue
        for entry in sorted(os.listdir(tier_dir)):
            entry_dir = os.path.join(tier_dir, entry)
            manifest_path = os.path.join(entry_dir, "puzzle.json")
            if os.path.isdir(entry_dir) and os.path.isfile(manifest_path):
                with open(manifest_path, encoding="utf-8") as f:
                    manifest = json.load(f)
                manifest = dict(manifest)
                manifest["folder"] = f"{folder_prefix}/{entry}"
                puzzles.append(manifest)

    rows_path = os.path.join(REPO_ROOT, "archive/dead-ends", "rows.json")
    if os.path.isfile(rows_path):
        with open(rows_path, encoding="utf-8") as f:
            rows_doc = json.load(f)
        for row in rows_doc.get("rows", []):
            row = dict(row)
            row["folder"] = None
            puzzles.append(row)

    return puzzles


def build_counts(puzzles):
    counts = {"big": 0, "mid": 0, "small": 0, "solved": 0, "dead-end": 0}
    for p in puzzles:
        tier = p.get("tier")
        if tier in counts:
            counts[tier] += 1
    return counts


def build_index_doc(puzzles):
    return {
        "schema_version": 1,
        "generated_on": PRICE_SNAPSHOT["date"],
        "price_snapshot": PRICE_SNAPSHOT,
        "counts": build_counts(puzzles),
        "totals_by_status": build_status_totals(puzzles),
        "puzzles": puzzles,
    }


def fmt_usd(value):
    if not isinstance(value, (int, float)):
        return ""
    return f"{value:,.0f}" if value == int(value) else f"{value:,.2f}"


def fmt_prize(prize):
    amount = prize.get("amount")
    asset = prize.get("asset", "")
    if amount is None:
        return ""
    if isinstance(amount, float) and amount == int(amount):
        amount_str = f"{int(amount):,}"
    elif isinstance(amount, (int, float)):
        amount_str = f"{amount:,}"
    else:
        amount_str = str(amount)
    return f"{amount_str} {asset}".strip()


def last_verified(p):
    dates = [a.get("verified_on") for a in p.get("addresses", []) if a.get("verified_on")]
    return max(dates) if dates else p.get("last_updated", "")


def puzzle_link(p, tier_relative=False):
    title = p.get("title") or p.get("slug", "")
    folder = p.get("folder")
    if folder:
        target = os.path.basename(folder) if tier_relative else folder
        return f"[{title}]({target}/)"
    return title


def sort_key_usd_desc(p):
    usd = p.get("prize", {}).get("usd_estimate")
    # None sorts last: use a flag then negative value for descending order.
    if not isinstance(usd, (int, float)):
        return (1, 0)
    return (0, -usd)


def row_big_mid_small(p, tier_relative=False):
    prize = p.get("prize", {})
    return "| {link} | {prize} | {usd} | {chain} | {types} | {remains} | {checked} | {status} |".format(
        link=puzzle_link(p, tier_relative),
        prize=fmt_prize(prize),
        usd=fmt_usd(prize.get("usd_estimate")),
        chain=p.get("chain", ""),
        types=", ".join(p.get("puzzle_type", [])),
        remains=p.get("difficulty_left", ""),
        checked=last_verified(p),
        status=p.get("status", ""),
    )


def row_solved(p, tier_relative=False):
    solutions = p.get("solutions", [])
    sol = solutions[0] if solutions else {}
    payout_txid = sol.get("payout_txid", "")
    explorer = sol.get("explorer", "")
    payout_link = f"[{payout_txid}]({explorer})" if payout_txid and explorer else payout_txid
    return "| {link} | {cashed} | {tx} | {date} | {lesson} |".format(
        link=puzzle_link(p, tier_relative),
        cashed=sol.get("payout_amount", ""),
        tx=payout_link,
        date=sol.get("date", ""),
        lesson=p.get("difficulty_note", ""),
    )


def row_dead_end(p, tier_relative=False):
    prize = p.get("prize", {})
    return "| {link} | {announced} | {why} | {verified} | {lesson} |".format(
        link=puzzle_link(p, tier_relative),
        announced=fmt_prize(prize),
        why=p.get("dead_end_reason", ""),
        verified=last_verified(p),
        lesson=p.get("difficulty_note", ""),
    )


def build_table(puzzles, tier, header, row_fn, empty_note, tier_relative=False):
    rows = [p for p in puzzles if p.get("tier") == tier]
    rows.sort(key=sort_key_usd_desc)
    if not rows:
        return f"{header}\n\n_{empty_note}_"
    lines = [header] + [row_fn(p, tier_relative) for p in rows]
    return "\n".join(lines)


def build_status_totals(puzzles):
    assets = ("BTC", "ETH", "AR", "LTC", "SOL", "USDT", "USDC")
    totals = {
        status: {"entries": 0, "amounts": dict.fromkeys(assets, Decimal(0)),
                 "usd_estimate": Decimal(0)}
        for status in ("open", "watch")
    }
    for puzzle in puzzles:
        status = puzzle.get("status")
        if status not in totals:
            continue
        group = totals[status]
        group["entries"] += 1
        prize = puzzle.get("prize", {})
        asset, amount = prize.get("asset"), prize.get("amount")
        if isinstance(amount, (int, float)):
            value = Decimal(str(amount))
            if asset == "sats":
                asset, value = "BTC", value / 100_000_000
            if asset in group["amounts"]:
                group["amounts"][asset] += value
        usd = prize.get("usd_estimate")
        if isinstance(usd, (int, float)):
            group["usd_estimate"] += Decimal(str(usd))
    for group in totals.values():
        group["amounts"] = {asset: float(value) for asset, value in group["amounts"].items()}
        group["usd_estimate"] = float(group["usd_estimate"])
    return totals


def build_totals_block(puzzles):
    totals = build_status_totals(puzzles)
    opened, watched = totals["open"], totals["watch"]
    rows = [
        "| Asset | Open | Watchlist |",
        "|---|---:|---:|",
    ]
    for asset, digits in (("BTC", 4), ("ETH", 3), ("AR", 2), ("LTC", 3),
                          ("SOL", 3), ("USDT", 2), ("USDC", 2)):
        open_amount, watch_amount = (g["amounts"][asset] for g in (opened, watched))
        rows.append(f"| {asset} | {open_amount:,.{digits}f} | {watch_amount:,.{digits}f} |")
    rows += [
        f"| **Catalog entries** | **{opened['entries']}** | **{watched['entries']}** |",
        f"| **Approx. USD** | **${opened['usd_estimate']:,.0f}** | **${watched['usd_estimate']:,.0f}** |",
    ]
    p = PRICE_SNAPSHOT
    note = (
        f"Price snapshot {p['date']}: BTC ${p['BTC']:,}, ETH ${p['ETH']:,}, AR ${p['AR']}, "
        f"LTC ${p['LTC']}, SOL ${p['SOL']:.2f}. USD totals sum the catalog estimates; "
        "entries without a USD estimate still count as entries. Watchlist values are not included "
        "in the open total. Funding dates vary by entry; these are not live balances."
    )
    return "\n".join(rows) + "\n\n" + note


def build_root_block(puzzles):
    parts = [
        "## Big prizes (>= $10,000)\n",
        build_table(puzzles, "big", BIG_MID_SMALL_HEADER, row_big_mid_small, "No puzzles in this tier yet."),
        "\n\n## Mid prizes ($100 to $10,000)\n",
        build_table(puzzles, "mid", BIG_MID_SMALL_HEADER, row_big_mid_small, "No puzzles in this tier yet."),
        "\n\n## Small prizes (< $100)\n",
        build_table(puzzles, "small", BIG_MID_SMALL_HEADER, row_big_mid_small, "No puzzles in this tier yet."),
        "\n\n## Solved and cashed\n",
        build_table(puzzles, "solved", SOLVED_HEADER, row_solved, "None yet."),
    ]
    return "".join(parts)


def build_tier_block(puzzles, tier):
    if tier in ("big", "mid", "small"):
        return build_table(puzzles, tier, BIG_MID_SMALL_HEADER, row_big_mid_small, "No puzzles in this tier yet.", tier_relative=True)
    if tier == "solved":
        return build_table(puzzles, tier, SOLVED_HEADER, row_solved, "None yet.", tier_relative=True)
    return build_table(puzzles, tier, DEAD_END_HEADER, row_dead_end, "None logged yet.", tier_relative=True)


def replace_named_block(text, start_marker, end_marker, new_block):
    start = text.find(start_marker)
    end = text.find(end_marker)
    if start == -1 or end == -1 or end < start:
        return text
    before = text[: start + len(start_marker)]
    after = text[end:]
    return f"{before}\n{new_block}\n{after}"


def replace_generated_block(text, new_block):
    start = text.find(GENERATED_START)
    end = text.find(GENERATED_END)
    if start == -1 or end == -1 or end < start:
        raise ValueError("generated block markers not found or out of order")
    before = text[: start + len(GENERATED_START)]
    after = text[end:]
    return f"{before}\n{new_block}\n{after}"


def process_readme(path, new_block, check, changed_files, totals_block=None):
    with open(path, encoding="utf-8") as f:
        original = f.read()
    updated = replace_generated_block(original, new_block)
    if totals_block is not None:
        updated = replace_named_block(updated, TOTALS_START, TOTALS_END, totals_block)
    if updated != original:
        changed_files.append(path)
        if not check:
            with open(path, "w", encoding="utf-8") as f:
                f.write(updated)


def main():
    parser = argparse.ArgumentParser(description="Build puzzles.json and the generated README tables.")
    parser.add_argument("--check", action="store_true", help="exit 1 if regenerating would change any file; do not write")
    args = parser.parse_args()

    puzzles = load_puzzles()
    index_doc = build_index_doc(puzzles)
    index_json = json.dumps(index_doc, indent=2, ensure_ascii=False, sort_keys=False) + "\n"

    changed_files = []

    puzzles_json_path = os.path.join(REPO_ROOT, "puzzles.json")
    existing_json = ""
    if os.path.isfile(puzzles_json_path):
        with open(puzzles_json_path, encoding="utf-8") as f:
            existing_json = f.read()
    if existing_json != index_json:
        changed_files.append(puzzles_json_path)
        if not args.check:
            with open(puzzles_json_path, "w", encoding="utf-8") as f:
                f.write(index_json)

    root_readme = os.path.join(REPO_ROOT, "README.md")
    root_block = build_root_block(puzzles)
    process_readme(root_readme, root_block, args.check, changed_files, totals_block=build_totals_block(puzzles))

    for folder_prefix, tier in TIERS:
        tier_readme = os.path.join(REPO_ROOT, folder_prefix, "README.md")
        if not os.path.isfile(tier_readme):
            continue
        tier_block = build_tier_block(puzzles, tier)
        process_readme(tier_readme, tier_block, args.check, changed_files)

    if args.check:
        if changed_files:
            print("STALE: regenerating would change:")
            for path in changed_files:
                print(f"  {os.path.relpath(path, REPO_ROOT)}")
            sys.exit(1)
        print("OK: puzzles.json and all generated README blocks are up to date.")
        sys.exit(0)

    print(f"Wrote {os.path.relpath(puzzles_json_path, REPO_ROOT)} and updated {len(changed_files)} file(s).")
    for path in changed_files:
        print(f"  {os.path.relpath(path, REPO_ROOT)}")


if __name__ == "__main__":
    main()
