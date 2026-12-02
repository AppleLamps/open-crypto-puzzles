#!/usr/bin/env python3
"""
check_video_tags.py -- which BIP-0039 words do the challenge video's YouTube tags add
to the words already swept?

Why it exists (analysis/leads.md, lead 5): the author's written rules list "description,
tags, title" as video channels, and the post's own tags are where `fork` and `round` were
found. The video's tags had never been read. They are in the page source as a keywords list.

The 10 tags below were read on 2026-12-02 from the live page and, identically, from the
Wayback Machine capture of 2020-06-13 (4 months after publication), so they are not a later
edit. The tool tokenises them, intersects with the BIP-0039 list, and removes every word that
already appears in a pool this folder has swept (data/reading-order-pool.json and
data/video-onscreen-words.json).

    python3 tools/check_video_tags.py --wordlist PATH          # the check
    python3 tools/check_video_tags.py --wordlist PATH --selftest

The BIP-0039 list is not shipped here. PATH is the canonical english.txt; its SHA-256 is
verified, as in sweep_reading_order.py. Offline, stdlib only.

--selftest is the witness. The same code run on the post's tags (archived 2020-05-28, known
to contain `fork` and `round`) must find `fork` and `round` and nothing that is not a
dictionary word, and a planted word must be reported as new.
"""
import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WORDLIST_SHA256 = "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"

# og:video:tag of https://www.youtube.com/watch?v=w4mpiuBP_aY, 10 tags, same on 2020-06-13
VIDEO_TAGS = ["mining rig", "mining hardware", "guntis vitolins", "bitcoin", "ethereum",
              "top altcoins", "altseason", "portfolio", "altcoins for 2020", "bitcoin generator"]
# footer of the post, Wayback capture of 2020-05-28 (clues/author-posts.md)
POST_TAGS = ["altcoin season", "altcoins", "bitcoin", "bull market", "crypto pumping",
             "ethereum", "ethereum fork", "round"]


def load_wordlist(path):
    words = open(path, "rb").read().decode("utf-8").split()
    if len(words) != 2048:
        sys.exit("wordlist has %d words, expected 2048" % len(words))
    digest = hashlib.sha256(("\n".join(words) + "\n").encode("utf-8")).hexdigest()
    if digest != WORDLIST_SHA256:
        sys.exit("wordlist SHA-256 is %s, expected %s" % (digest, WORDLIST_SHA256))
    return set(words)


def tokens(tags):
    return sorted(set(re.findall(r"[a-z]+", " ".join(tags).lower())))


def swept_words():
    """Every alphabetic token in the swept pools, underscore-prefixed notes excluded."""
    seen = set()

    def walk(x):
        if isinstance(x, str):
            seen.update(re.findall(r"[a-z]+", x.lower()))
        elif isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for k, y in x.items():
                if not k.startswith("_"):
                    walk(y)
    for name in ("reading-order-pool.json", "video-onscreen-words.json"):
        walk(json.load(open(os.path.join(DATA, name), encoding="utf-8")))
    return seen


def analyse(tags, wl, swept):
    dict_words = [t for t in tokens(tags) if t in wl]
    return dict_words, [w for w in dict_words if w not in swept]


def selftest(wl, swept):
    d, new = analyse(POST_TAGS, wl, set())            # nothing swept: every dictionary word is "new"
    assert "fork" in d and "round" in d, ("witness failed: known tag words not re-found", d)
    assert all(w in wl for w in d)
    assert "ethereum" not in d and "bitcoin" not in d  # non-dictionary tokens stay out
    d2, new2 = analyse(POST_TAGS + ["zebra"], wl, swept)
    assert "zebra" in new2, "planted word was not reported as new"
    d3, _ = analyse(VIDEO_TAGS, wl, swept)
    print("witness: post tags give %s (fork and round re-found); planted word reported new: OK" % d)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--wordlist", default=os.environ.get("BIP39_WORDLIST"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if not a.wordlist:
        sys.exit("supply --wordlist PATH or set BIP39_WORDLIST")
    wl = load_wordlist(a.wordlist)
    swept = swept_words()
    if a.selftest:
        selftest(wl, swept)
        print("SELFTEST OK")
        return 0
    d, new = analyse(VIDEO_TAGS, wl, swept)
    print("tags: %d, tokens: %s" % (len(VIDEO_TAGS), tokens(VIDEO_TAGS)))
    print("BIP39 words among the tags:", d)
    print("already in a swept pool:", [w for w in d if w in swept])
    print("NEW to every swept pool:", new)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
