# Solana Puzzles #4 (0.834 SOL, [OPEN])

An image and twelve hints are intended to yield a 12-word seed phrase. The active page advertises 0.8 SOL; the named wallet currently holds 0.834 SOL.

## At a glance

| | |
|---|---|
| Author | [SolanaPuzzles](https://solanapuzzles.com/) |
| Published | Exact public date unknown; Funding and the page timer suggest approximately September 2025, but an exact public launch date is not verified. |
| Prize | 0.834 SOL; about $63 at the 2026-08-16 price snapshot |
| Chain | solana |
| Escrow | `DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne` ([explorer](https://solscan.io/account/DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne)) |
| Last on-chain check | 2026-12-02; funded-unspent, 834,000,000 lamports, slot 476456864 (RPC); earlier observation in [funding evidence](data/evidence-2026-10-01.json) |
| Status | OPEN |
| Puzzle type | bip39-seed, image-stego, word-selection |
| Target format | 12-word BIP-39 phrase, Phantom default path `m/44'/501'/0'/0'` (SLIP-0010 ed25519), empty passphrase; a non-default path is not excluded |
| Certified oracle | yes: `tools/oracle.py --selftest` (official SLIP-0010 ed25519 and BIP-39 vectors, plus end-to-end agreement with `bip_utils`) |
| What remains | reading the twelve words out of the image and the numbers-station audio behind the QR; several channels are deliberately noised. No candidate seed assembled yet. |
| Series | Solana Puzzles |

## The puzzle as published

The puzzle page is marked ACTIVE, gives twelve hints and names Phantom as the intended wallet. Its displayed prize is 0.8 SOL. I link the author's image and hints rather than copy them. The homepage has a deliberate decoy route before linking the actual numbered page; the page and exact escrow address are the identity used here.

The page advertises 0.8 SOL. The observed wallet contains 0.834 SOL. USD estimate uses the verified 2026-08-16 historical SOL quote of $75.27983398665542, rounded to the nearest dollar.

## What is understood

The fresh explorer page displays 0.834 SOL and two incoming transfers. An independent earlier finalized RPC observation on 2026-10-01 at slot 452162643 reported 834000000 lamports. The timer and first funding suggest approximately September 2025, but neither establishes an exact public launch date. Phantom's name alone does not certify a derivation path or optional passphrase.

834000000 lamports (0.834 SOL); explorer displays 2 incoming transfers of 0.417 SOL and no outgoing transfer. I requested the linked public source with cache reuse disabled.
The retrieval timestamp records when that response was available for review; explorer lag
or upstream caching cannot be excluded. Funding evidence is not a guarantee that a puzzle
remains solvable, or that a particular person owns the funds.

## What is understood (2026-12-02 session)

The derivation is now pinned and certified, and the machine-readable parts of the image are
decoded. Full detail in [analysis/tested.md](analysis/tested.md) and
[data/puzzle4-elements.json](data/puzzle4-elements.json).

- **Escrow**: 834,000,000 lamports, unspent, confirmed by RPC at slot 476456864.
- **Oracle**: built and certified three ways; a NO MATCH under the Phantom default path is a
  real negative.
- **QR code** (bottom right) decodes to `https://www.youtube.com/watch?v=QhXQo-h0lwc`, a
  numbers-station audio. Likely one word channel; not yet transcribed (needs YouTube access).
- **Confirmed decoys**, matching the author's own hints: the rotated Xhosa phrase reads "this
  means nothing"; the Base58 string `5HueCGU8rMjxEXxiPuD5Du...` is the most famous example
  Bitcoin key (the "whale"); a stray non-binary digit sits inside the cyan binary block.
- **In-image ciphers confirmed**: ROT13 (`uryyb jbeyq` -> "hello world") and string reversal
  ("Not your keys, not your coins").
- **Word-search grid** (6x11) transcribed; a Caesar shift plus a non-obvious reading direction
  is the likely mechanism.

## What has been tested

No 12-word phrase has been assembled, so **0 candidates have been run against the escrow**.
The [ledger](analysis/tested.md) records the setup checks and verified decodes.

## Open leads, ranked

1. Transcribe the numbers-station audio behind the QR and convert it under the image's own
   `1=1..5=5` / A1Z26 conventions (needs a machine that can reach YouTube).
2. Solve the 6x11 word-search grid under a Caesar shift (0-25), scanning all eight directions
   for BIP-39 words.
3. Combine the two binary blocks by set difference / XOR per the "remove what both share"
   hint.
4. Pixel-inspect the cat's eyes and the envelopes for embedded values.
5. Assemble accumulating words and test through `tools/oracle.py`; the built-in checksum
   filter rejects most wrong orderings.

Full notes: [analysis/leads.md](analysis/leads.md).

## Files in this folder

| Path | What it is |
|---|---|
| [puzzle.json](puzzle.json) | Manifest, author attribution, balance scope and source links |
| [tools/oracle.py](tools/oracle.py) | Certified candidate checker: BIP-39 -> SLIP-0010 ed25519 (Phantom path) -> Solana address, self-testing, wordlist supplied by path |
| [analysis/tested.md](analysis/tested.md) | Setup checks and verified decodes |
| [analysis/leads.md](analysis/leads.md) | The twelve hints mapped to image elements, ranked leads |
| [data/puzzle4-elements.json](data/puzzle4-elements.json) | Transcribed image elements and verified decodes |
| [data/evidence-2026-10-01.json](data/evidence-2026-10-01.json) | Earlier timestamped balance observation and price evidence |

Original puzzle materials remain on their authors' sites. No solution or recovered private
material is included.

## Sources

- [Author material, read 2026-10-01; publication timing explained above](https://solanapuzzles.com/puzzle4.html) (2026-10-01).
- [Public funding evidence, read 2026-10-01](https://solscan.io/account/DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne) (2026-10-01).
- [Historical SOL/USD quote for 2026-08-16, read 2026-10-01](https://api.coingecko.com/api/v3/coins/solana/history?date=16-08-2026) (2026-10-01).
