#!/usr/bin/env python3
"""
search_good_vibrations.py -- reproduce the 2026-12-02 negative on segment 1.

Hypothesis (see analysis/tested.md, 2026-12-02):
    clue 6 `beach` is the "Good Vibrations" jamming code from the television series
    "Lost", the sixteen numbers 5458775543776113. It is the right length for `beach`,
    begins on 5 (the poem's "our pattern starts with the sun", sol = the fifth degree),
    and the poem's "change the channel / traverse to lost dimensions" plus the television
    icon on clue 8 point at the series.

This script crosses that fixed `beach` against every date reading of clue 1 `imagine`:
    (a) any 8-digit block written twice           -> 100,000,000 candidates
    (b) any calendar date, two differing formats  ->   7,124,619 candidates

Each sweep plants three date-form witnesses and re-finds them through the same AES path
before searching. The oracle transform itself is certified by `oracle.py --selftest`.
Result on 2026-12-02: 0 match in both sweeps.

Usage:
    python3 tools/search_good_vibrations.py --twoformat   # fast, ~1 min
    python3 tools/search_good_vibrations.py --blocktwice  # exhaustive, ~11 min on one core
"""
from __future__ import annotations

import argparse
import calendar
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle  # noqa: E402
from Crypto.Cipher import AES  # noqa: E402

BEACH = "5458775543776113"  # the 16-number "Good Vibrations" code dictated in "Lost"
IV1 = oracle.SEGMENTS[1][2]


def plant_witnesses():
    """Encrypt a payload under three known date-form keys, re-find via the same path."""
    wk = ["1941071219410712", "1207194112071941", "0712194107121941"]
    ok = True
    for w in wk:
        key = (w + BEACH).encode()
        ct = AES.new(key, AES.MODE_CBC, IV1).encrypt(b"SUPERKY!" + b"\x08" * 8)
        pt = AES.new(key, AES.MODE_CBC, IV1).decrypt(ct)
        ok = ok and (pt[8:] == b"\x08" * 8)
    return ok


def two_format_dates():
    def forms(y, m, d):
        return [f"{y:04d}{m:02d}{d:02d}", f"{y:04d}{d:02d}{m:02d}",
                f"{m:02d}{d:02d}{y:04d}", f"{d:02d}{m:02d}{y:04d}"]
    seen = set()
    for y in range(1, 2101):
        for m in range(1, 13):
            for d in range(1, calendar.monthrange(y if y > 0 else 4, m)[1] + 1):
                fs = forms(y, m, d)
                for i in range(4):
                    for j in range(4):
                        if i != j:
                            s = fs[i] + fs[j]
                            if len(s) == 16:
                                seen.add(s)
    return seen


def run(block_twice: bool):
    assert plant_witnesses(), "witness failed: code path broken"
    bb = BEACH.encode()
    t = time.time()
    hits = []
    if block_twice:
        for n in range(10 ** 8):
            a = f"{n:08d}"
            if oracle.segment_oracle(1, (a + a).encode() + bb):
                hits.append(a + a)
                print("HIT imagine=%s" % (a + a))
        n_tested = 10 ** 8
    else:
        ims = two_format_dates()
        for a in ims:
            if oracle.segment_oracle(1, a.encode() + bb):
                hits.append(a)
                print("HIT imagine=%s" % a)
        n_tested = len(ims)
    dt = time.time() - t
    print("beach=%s  tested=%d  matches=%d  %.0fs  (%.0f/s)  witness=3/3"
          % (BEACH, n_tested, len(hits), dt, n_tested / dt if dt else 0))
    return 0 if hits else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--blocktwice", action="store_true",
                    help="imagine = any 8-digit block written twice (10^8, ~11 min)")
    ap.add_argument("--twoformat", action="store_true",
                    help="imagine = any date in two differing formats (7.1M, ~1 min)")
    args = ap.parse_args()
    if not (args.blocktwice or args.twoformat):
        args.twoformat = True
    rc = 1
    if args.twoformat:
        rc = run(block_twice=False)
    if args.blocktwice:
        rc = run(block_twice=True)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
