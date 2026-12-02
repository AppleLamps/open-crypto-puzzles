#!/usr/bin/env python3
"""snapshot.py: read the DEPLOYED round 3 challenges from mainnet into snap.json.

Fetches eth_getCode and storage slots 0..23 for the 7 challenges (addresses from
data/challenges.json) and the 16 adjacency-table entries of GameBitboard. The result is
what harness.py executes locally. Read only: no transaction is built or sent.

    python3 tools/deployed_diff/snapshot.py          # writes tools/deployed_diff/snap.json
"""
import json, os, urllib.request
from Crypto.Hash import keccak

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data", "challenges.json")
URLS = ["https://ethereum-rpc.publicnode.com", "https://eth.drpc.org"]


def k256(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def rpc_batch(calls):
    last = None
    for url in URLS:
        try:
            body = json.dumps([{"jsonrpc": "2.0", "id": i, "method": m, "params": p}
                               for i, (m, p) in enumerate(calls)]).encode()
            req = urllib.request.Request(url, body, {"Content-Type": "application/json"})
            out = sorted(json.load(urllib.request.urlopen(req, timeout=60)), key=lambda x: x["id"])
            return [o["result"] for o in out]
        except Exception as e:  # try the next endpoint
            last = e
    raise last


def w(n):
    return int(n).to_bytes(32, "big")


def main():
    data = json.load(open(DATA))
    snap = {}
    for c in data["challenges"]:
        a = c["address"]
        calls = [("eth_getCode", [a, "latest"])] + [("eth_getStorageAt", [a, hex(s), "latest"]) for s in range(24)]
        res = rpc_batch(calls)
        snap[c["name"]] = {"address": a, "code": res[0],
                           "slots": {str(i): res[1 + i] for i in range(24) if int(res[1 + i], 16)}}
        print(c["name"].ljust(13), a, "code bytes", (len(res[0]) - 2) // 2)
    bb = snap["GameBitboard"]["address"]
    slots = [int.from_bytes(k256(w(k) + w(0)), "big") for k in range(16)]
    res = rpc_batch([("eth_getStorageAt", [bb, hex(s), "latest"]) for s in slots])
    snap["GameBitboard"]["moves"] = {str(s): int(r, 16) for s, r in zip(slots, res)}
    json.dump(snap, open(os.path.join(HERE, "snap.json"), "w"))
    print("wrote snap.json")


if __name__ == "__main__":
    main()
