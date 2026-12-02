#!/usr/bin/env python3
"""
oracle.py -- candidate checker for Solana Puzzles #4.

The puzzle publishes no key. The answer is a 12-word BIP-39 seed phrase entered
into a Phantom wallet; the escrow is the Solana account that phrase derives to.
This oracle takes a candidate phrase and reports MATCH / NO MATCH against the
escrow `DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne`.

Derivation (Phantom default, the convention the puzzle page names):

    phrase --PBKDF2-HMAC-SHA512--> 64-byte seed   (BIP-39, empty passphrase)
    seed   --SLIP-0010 ed25519---> key at m/44'/501'/0'/0'
    key    --ed25519 pubkey------> 32 bytes
    pubkey --base58--------------> Solana address

Only an exact address match counts. Checksum validity or a derived address that
is merely well-formed is not a solution.

CAVEAT on negatives. The site names Phantom, which fixes the path and the empty
passphrase used here, and `--selftest` certifies that this code reproduces the
official SLIP-0010 ed25519 and BIP-39 test vectors and agrees with an independent
library (bip_utils) end to end. So a NO MATCH is a real negative *under this
convention*. It does not rule out a non-default path or a passphrase; `--path`
lets you test another path, and those remain a fallback, not the assumed answer.

The BIP-39 English wordlist is not shipped in this repository (AGENTS.md: no
wordlists). Supply it with --wordlist PATH or $BIP39_WORDLIST; its SHA-256 is
verified. Canonical file:
  https://raw.githubusercontent.com/bitcoin/bips/master/bip-0039/english.txt

Usage:
    python3 tools/oracle.py --selftest
    python3 tools/oracle.py --wordlist english.txt "word1 word2 ... word12"
    python3 tools/oracle.py --wordlist english.txt --stdin      # one phrase per line
    python3 tools/oracle.py --wordlist english.txt --path "m/44'/501'/0'/0'" "<phrase>"
"""
import argparse
import hashlib
import hmac
import os
import sys
import unicodedata

import base58
from nacl.signing import SigningKey

ESCROW = "DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne"
DEFAULT_PATH = "m/44'/501'/0'/0'"
WORDLIST_SHA256 = "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"
HARDENED = 0x80000000


# ---- BIP-39 ----------------------------------------------------------------
def load_wordlist(path):
    with open(path, "rb") as f:
        words = f.read().decode("utf-8").split()
    if len(words) != 2048:
        sys.exit("wordlist has %d words, expected 2048" % len(words))
    digest = hashlib.sha256(("\n".join(words) + "\n").encode("utf-8")).hexdigest()
    if digest != WORDLIST_SHA256:
        sys.exit("wordlist SHA-256 is %s, expected %s" % (digest, WORDLIST_SHA256))
    return words


def mnemonic_to_seed(mnemonic, passphrase=""):
    m = unicodedata.normalize("NFKD", mnemonic.strip())
    salt = unicodedata.normalize("NFKD", "mnemonic" + passphrase)
    return hashlib.pbkdf2_hmac("sha512", m.encode(), salt.encode(), 2048, 64)


def valid_checksum(words_list, wordlist):
    """True if an 12/15/18/21/24-word phrase has a valid BIP-39 checksum."""
    try:
        idx = [wordlist.index(w) for w in words_list]
    except ValueError:
        return False
    bits = "".join(f"{i:011b}" for i in idx)
    n = len(words_list) * 11
    ent_len = n - n // 33
    ent = int(bits[:ent_len], 2).to_bytes(ent_len // 8, "big")
    chk = bits[ent_len:]
    h = bin(int.from_bytes(hashlib.sha256(ent).digest(), "big"))[2:].zfill(256)
    return h[: n // 33] == chk


# ---- SLIP-0010 ed25519 -----------------------------------------------------
def slip10_master(seed):
    I = hmac.new(b"ed25519 seed", seed, hashlib.sha512).digest()
    return I[:32], I[32:]  # key, chain code


def slip10_ckd(key, chain, index):
    # ed25519 supports hardened derivation only
    if index < HARDENED:
        index += HARDENED
    data = b"\x00" + key + index.to_bytes(4, "big")
    I = hmac.new(chain, data, hashlib.sha512).digest()
    return I[:32], I[32:]


def parse_path(path):
    out = []
    for part in path.split("/"):
        part = part.strip()
        if part in ("m", ""):
            continue
        hardened = part.endswith("'") or part.endswith("h")
        num = int(part.rstrip("'h"))
        out.append(num + HARDENED if hardened else num)
    return out


def derive_key(seed, path=DEFAULT_PATH):
    key, chain = slip10_master(seed)
    for index in parse_path(path):
        key, chain = slip10_ckd(key, chain, index)
    return key


def address_from_phrase(mnemonic, passphrase="", path=DEFAULT_PATH):
    seed = mnemonic_to_seed(mnemonic, passphrase)
    key = derive_key(seed, path)
    pub = SigningKey(key).verify_key.encode()
    return base58.b58encode(pub).decode()


def check(mnemonic, target=ESCROW, passphrase="", path=DEFAULT_PATH):
    return address_from_phrase(mnemonic, passphrase, path) == target


# ---- certification ---------------------------------------------------------
def selftest():
    # 1. Official SLIP-0010 ed25519 test vector 1 (seed 000102...0f).
    seed = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    k, c = slip10_master(seed)
    assert k.hex() == "2b4be7f19ee27bbf30c667b642d5f4aa69fd169872f8fc3059c08ebae2eb19e7", k.hex()
    assert c.hex() == "90046a93de5380a72b5e45010748567d5ea02bbf6522f979e05c0d8d8ca9fffb", c.hex()
    k1, c1 = slip10_ckd(k, c, 0)  # m/0'
    assert k1.hex() == "68e0fe46dfb67e368c75379acec591dad19df3cde26e63b93a8e704f1dade7a3", k1.hex()
    # public key per SLIP-0010 is 0x00 || ed25519_point(k); check the point bytes.
    pub0 = SigningKey(k).verify_key.encode()
    assert pub0.hex() == "a4b2856bfec510abab89753fac1ac0e1112364e7d250545963f135f2a33188ed", pub0.hex()

    # 2. Official BIP-39 Trezor vector: 'abandon'x11 + 'about', passphrase TREZOR.
    m = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
    seed_t = mnemonic_to_seed(m, "TREZOR")
    assert seed_t.hex() == (
        "c55257c360c07c72029aebc1b53c05ed0362ada38ead3e3e9efa3708e5349553"
        "1f09a6987599d18264c1e1c92f2cf141630c7a3c4ab7c81b2f001698e7463b04"
    ), seed_t.hex()

    # 3. Independent-library agreement, full BIP-39 -> Solana address, no passphrase.
    try:
        from bip_utils import Bip39SeedGenerator, Bip44, Bip44Coins, Bip44Changes
        ref = (
            Bip44.FromSeed(Bip39SeedGenerator(m).Generate(), Bip44Coins.SOLANA)
            .Purpose().Coin().Account(0).Change(Bip44Changes.CHAIN_EXT)
            .PublicKey().ToAddress()
        )
        mine = address_from_phrase(m, "", DEFAULT_PATH)
        assert mine == ref, f"path/address mismatch vs bip_utils: {mine} != {ref}"
        libcheck = f"bip_utils agrees: {ref}"
    except ImportError:
        libcheck = "bip_utils not present: cross-check skipped (vectors 1 and 2 still certify the math)"

    # 4. A matcher that must say NO to a wrong phrase, and the target is not trivially hit.
    assert not check(m), "false positive: the all-abandon test phrase is not the escrow"

    print("SLIP-0010 ed25519 vector 1: OK")
    print("BIP-39 Trezor seed vector:  OK")
    print(libcheck)
    print("SELFTEST OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("phrase", nargs="?", help="a 12-word seed phrase")
    ap.add_argument("--wordlist", default=os.environ.get("BIP39_WORDLIST"))
    ap.add_argument("--path", default=DEFAULT_PATH)
    ap.add_argument("--passphrase", default="")
    ap.add_argument("--stdin", action="store_true", help="read one phrase per line")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--no-checksum", action="store_true",
                    help="do not require a valid BIP-39 checksum before checking")
    a = ap.parse_args()

    if a.selftest:
        selftest()
        return 0

    wl = load_wordlist(a.wordlist) if a.wordlist else None

    def consider(phrase):
        words = phrase.split()
        if wl is not None and not a.no_checksum and len(words) in (12, 15, 18, 21, 24):
            if not valid_checksum(words, wl):
                return False
        return check(phrase, path=a.path, passphrase=a.passphrase)

    if a.stdin:
        matched = False
        for line in sys.stdin:
            phrase = line.strip()
            if phrase and consider(phrase):
                print("MATCH", phrase)
                matched = True
        return 0 if matched else 1

    if not a.phrase:
        sys.exit('usage: oracle.py --selftest | --wordlist PATH "<12 words>" | --stdin')
    addr = address_from_phrase(a.phrase, a.passphrase, a.path)
    if addr == ESCROW:
        print("MATCH", a.phrase)
        print("address:", addr)
        print("\nSTOP. Hand the phrase to the human; do not broadcast. See AGENTS.md.")
        return 0
    print("NO MATCH")
    print("address:", addr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
