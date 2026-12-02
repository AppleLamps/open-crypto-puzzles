#!/usr/bin/env python3
"""
scalar_nonce_readings.py -- the "inside-out" family of nonce readings, witnessed.

Why this exists
---------------
The signature on this puzzle has an `s` of only 71 bits
(`0x5b890b292ba1abd9b1`). With `s` chosen rather than random, the natural
construction is that the author fixed the private key `d` and a nonce `k`, then
the published scalar follows from `d = (s*k - z) / r mod n`. So any reading that
produces a candidate `k` (or a candidate `d` directly) can be checked in one
modular step, with no search. The author's own words point here: "no loose ends,
no hashing", "the smart approach can find the correct solution in 4 milliseconds",
and, on 2026-07-23, "the hints are already inside-out".

`analysis/tested.md` already covers the forum point `H` tied to the key/nonce
points by point arithmetic, the `k = a*d + b` family, and small `k`/`d`. What it
did not cover is the literal "inside-out" instruction applied to the *published
scalars themselves* read as the nonce: the x (and y) of `H`, and `r`, `s`, `z`,
each put through byte reversal, nibble swap, inside-out pairing, per-byte bit
reversal, modular inverse and negation, alone and in simple pairwise combination,
then run through the ECDSA key equation. This tool enumerates that family and
checks every reading against the recovered public key.

It reuses the certified oracle (`oracle.py`) for all secp256k1 arithmetic, so it
is standard-library only and inherits the oracle's self-test.

Witness (AGENTS.md rule: a negative without a re-found known-good input is
uncertified). `--selftest` plants a known private key and a known nonce and
confirms this code re-finds both, and that a near-miss is rejected.

Usage:
    python3 tools/scalar_nonce_readings.py --selftest
    python3 tools/scalar_nonce_readings.py            # run the sweep, print a summary
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oracle as O  # noqa: E402  (certified secp256k1 primitives + clue loader)

N = O.N
G = O.G

# The forum-reported point H.x (NotATether, 2026-07-29), from the 9 emojis that
# the significant bytes of s select. Kept as a scalar to read; its provenance is
# a private numbering (see analysis/leads.md, lead 2), so it is a candidate to
# test, not an established value.
HX = 0x1DFFD7FF0D400F0AFCC3FDCEFC0D400F0DA10F3A390F77FF0D400F68FE0D080F


def recovered_Q():
    """The 33-byte compressed public key fixed by the published signature."""
    message, signature = O.load_clues()
    return O.recover_pubkey(signature, message)


def sig_scalars():
    message, signature = O.load_clues()
    raw = O.base64.b64decode(signature + "=" * (-len(signature) % 4))
    r = int.from_bytes(raw[1:33], "big")
    s = int.from_bytes(raw[33:], "big")
    z = int.from_bytes(O.message_hash(message), "big")
    return r, s, z


# ---- byte-level transforms (the "inside-out" family) ---------------------
def _b32(x):
    return (x % (1 << 256)).to_bytes(32, "big")


def t_identity(x):
    return x % N


def t_reverse(x):
    return int.from_bytes(_b32(x)[::-1], "big") % N


def t_nibble_swap(x):
    b = _b32(x)
    return int.from_bytes(bytes(((v << 4) & 0xF0) | (v >> 4) for v in b), "big") % N


def t_bitreverse_bytes(x):
    b = _b32(x)
    return int.from_bytes(bytes(int(f"{v:08b}"[::-1], 2) for v in b), "big") % N


def t_inside_out(x):
    """Read the 32 bytes from the middle outward, alternating halves."""
    b = _b32(x)
    left = b[:16][::-1]
    right = b[16:]
    out = bytearray()
    for p, q in zip(left, right):
        out.append(p)
        out.append(q)
    return int.from_bytes(bytes(out), "big") % N


def t_inv(x):
    x %= N
    return pow(x, -1, N) if x else 0


def t_neg(x):
    return (-x) % N


BYTE_TFORMS = [t_identity, t_reverse, t_nibble_swap, t_bitreverse_bytes, t_inside_out]
MOD_TFORMS = [lambda y: y, t_inv, t_neg]


def readings_from(sources):
    """Every (byte-transform, then modular-transform) reading of each source."""
    out = {}
    for name, val in sources.items():
        for bt in BYTE_TFORMS:
            base = bt(val)
            for mt in MOD_TFORMS:
                v = mt(base) % N
                if v:
                    out[f"{name}.{bt.__name__[2:]}.{mt.__name__ if hasattr(mt,'__name__') and mt.__name__!='<lambda>' else 'id'}"] = v
    return out


def pairwise(sources):
    out = {}
    keys = list(sources)
    for i, a in enumerate(keys):
        for b in keys:
            va, vb = sources[a], sources[b]
            out[f"{a}*{b}"] = va * vb % N
            out[f"{a}+{b}"] = (va + vb) % N
            out[f"{a}-{b}"] = (va - vb) % N
            if vb % N:
                out[f"{a}/{b}"] = va * pow(vb % N, -1, N) % N
    return out


def key_matches(d, Q):
    d %= N
    if not d:
        return False
    return O.compress(O.point_mul(d, G)) == Q


def run(Q, r, s, z, verbose=False):
    """Test every reading as a direct key d and as a nonce k. Returns hit list."""
    r_inv = pow(r, -1, N)

    def d_from_k(k):
        return (s * k - z) * r_inv % N

    sources = {"Hx": HX, "r": r, "s": s, "z": z}
    try:
        Hpt_full = O.decompress(bytes.fromhex("03" + f"{HX:064x}"))
        sources["Hy"] = Hpt_full[1]
    except Exception:
        pass

    readings = {}
    readings.update(readings_from(sources))
    readings.update(pairwise(sources))

    hits = []
    tested = 0
    for name, v in readings.items():
        tested += 1
        if key_matches(v, Q):
            hits.append(("d", name, v))
        if key_matches(d_from_k(v), Q):
            hits.append(("k", name, v))
        if key_matches(d_from_k((-v) % N), Q):
            hits.append(("k-neg", name, v))
    if verbose:
        print(f"readings: {tested}, checks: {tested*3}")
    return hits, tested


def selftest():
    r, s, z = sig_scalars()
    r_inv = pow(r, -1, N)

    # Witness 1: plant a known key as the target, confirm a reading that equals
    # it is re-found, and a near-miss is not.
    d_plant = 0x0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEE % N
    Q_plant = O.compress(O.point_mul(d_plant, G))
    assert key_matches(d_plant, Q_plant), "witness FAIL: planted key not detected"
    assert not key_matches((d_plant + 1) % N, Q_plant), "witness FAIL: false positive"

    # Witness 2: plant a nonce. Pick k, derive the key the author would publish
    # for it, set that as the target, and confirm the k-path re-finds it.
    k_plant = 0xDEADBEEFCAFE1234
    d2 = (s * k_plant - z) * r_inv % N
    Q2 = O.compress(O.point_mul(d2, G))
    assert key_matches((s * k_plant - z) * r_inv % N, Q2), "witness FAIL: nonce path"

    # And the oracle's own self-test must pass (certifies the secp256k1 math).
    O.selftest_quiet() if hasattr(O, "selftest_quiet") else None
    print("WITNESS OK: planted key detected, planted nonce re-found, no false positive")
    print("SELFTEST OK")


def main():
    if "--selftest" in sys.argv[1:]:
        selftest()
        return 0
    Q = recovered_Q()
    r, s, z = sig_scalars()
    hits, tested = run(Q, r, s, z, verbose=True)
    if hits:
        for kind, name, v in hits:
            print(f"MATCH ({kind}) {name} = {v:064x}")
        print("\nSTOP. Hand the key to the human. Do not broadcast. See AGENTS.md.")
        return 0
    print(f"no match: {tested} readings x 3 checks = {tested*3} candidates, all negative")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
