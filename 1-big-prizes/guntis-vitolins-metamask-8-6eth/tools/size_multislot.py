#!/usr/bin/env python3
"""
size_multislot.py -- how big is the one open sweep left in this folder?

The reading-order model RO1 (tools/sweep_reading_order.py) and its one-floater
extension (tools/sweep_coins.py) are both closed and negative. The only sweep
lead still open is "two or more on-screen video words in the same phrase": RO1
with TWO of the four free video slots drawn from the on-screen word list instead
of one. This script prints the exact arrangement count for that model, so the
compute decision rests on a number rather than a guess.

Two things set the count:

1. How many on-screen words the floater list holds. The challenge author states
   in his own comment replies that only written words are needed (quoted in
   clues/author-posts.md, read 2026-12-02). That retires the auto-caption-only
   half of data/video-onscreen-words.json and leaves the 109 on-screen words.
   So the list to size against is 109, not the 181 that the one-floater sweep of
   2026-10-07 used.

2. The slot combinatorics. I reuse the exact occupied-slot enumeration of
   sweep_coins.video_layouts, then choose two of the occupied slots to hold
   floater words and leave the other two to pool words in reading order, with the
   same "at most two pool words between fog and parrot" constraint. The two
   floater words are an ordered distinct pair, N * (N - 1), because the two slots
   sit at fixed, distinct positions in the phrase.

    python3 tools/size_multislot.py                 # the sizes
    python3 tools/size_multislot.py --selftest      # witness: reproduce the committed one-floater count

The witness: with one floater slot instead of two, this script's enumeration must
reproduce the committed one-floater arrangement count 63,029,268,000 for N = 181
(analysis/tested.md, sweep of 2026-10-07) to the unit. Stdlib only, offline.
"""
import argparse
import itertools
import os
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sweep_reading_order as ro  # noqa: E402

PRE, MID = ro.PRE_SLOTS, ro.MID_SLOTS   # (1, 2, 3) before fog; (5..10) between fog and parrot
PRE_POOL, MID_POOL = 25, 2              # pool words available before fog, and between fog and parrot
POST_SETS, FORK = comb(18, 3), 5        # 816 post word-sets, 5 fork-slot choices, as in RO1

ONSCREEN_WRITTEN = 109                  # data/video-onscreen-words.json, on-screen half
ONSCREEN_PLUS_SPOKEN = 181             # the list the 2026-10-07 one-floater sweep used


def video_per_slots(nfloat):
    """Video arrangements per choice of floater words, with `nfloat` floater slots.

    Mirrors sweep_coins.video_layouts (four occupied free video slots, split j before
    fog and 4 - j after), then picks `nfloat` of the occupied slots as floaters and
    counts the pool-word placements for the rest. nfloat=1 is the committed model.
    """
    total = 0
    for j in range(0, 4):
        for ps in itertools.combinations(PRE, j):
            for ms in itertools.combinations(MID, 4 - j):
                occ = ps + ms
                for flos in itertools.combinations(occ, nfloat):
                    pp = tuple(s for s in ps if s not in flos)
                    mm = tuple(s for s in ms if s not in flos)
                    if len(mm) > MID_POOL:
                        continue
                    total += comb(PRE_POOL, len(pp)) * comb(MID_POOL, len(mm))
    return total


def arrangements(nfloat, nwords):
    """Total arrangements for `nfloat` floater slots drawn from `nwords` on-screen words."""
    words = 1
    for i in range(nfloat):
        words *= (nwords - i)   # ordered distinct floater words into the fixed floater slots
    return video_per_slots(nfloat) * words * POST_SETS * FORK


def selftest():
    one_181 = arrangements(1, ONSCREEN_PLUS_SPOKEN)
    assert video_per_slots(1) == 85350, ("one-floater video count", video_per_slots(1))
    assert one_181 == 63_029_268_000, ("committed one-floater count not reproduced", one_181)
    print("witness: one-floater video arrangements = 85,350; one-floater(N=181) = %s (committed 63,029,268,000): OK"
          % format(one_181, ","))
    print("SELFTEST OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--rate", type=float, default=425386.0,
                    help="measured derivations/second (default: the A100 rate of the 2026-10-07 sweep)")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    print("video arrangements per floater pair (two floater slots): %s"
          % format(video_per_slots(2), ","))
    print()
    for n, label in ((ONSCREEN_PLUS_SPOKEN, "181 on-screen + spoken (the 2026-10-07 list)"),
                     (ONSCREEN_WRITTEN, "109 on-screen written only (author: written words only)")):
        for nf in (1, 2):
            arr = arrangements(nf, n)
            valid = arr // 16
            secs = valid / a.rate
            print("%-11s N=%-3d  arrangements=%-21s valid~=%-18s  %6.1f h at %s d/s"
                  % ("%d-floater" % nf, n, format(arr, ","), format(valid, ","),
                     secs / 3600.0, format(int(a.rate), ",")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
