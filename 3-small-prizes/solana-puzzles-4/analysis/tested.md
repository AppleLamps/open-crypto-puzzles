# Negatives and verified facts: Solana Puzzles #4

This folder previously held no oracle, no tested candidates and no decoded material.
This session (2026-12-02) builds the oracle, re-verifies the escrow, and decodes the
machine-readable parts of the image. **No seed phrase has been assembled yet, so the
candidate count against the escrow is 0.** The rows below are setup checks and verified
decodes, recorded so the next person does not repeat them.

Oracle: `tools/oracle.py`. Witness for the derivation: `tools/oracle.py --selftest`
reproduces the official SLIP-0010 ed25519 test vector 1, the official BIP-39 Trezor seed
vector, and agrees end to end with an independent library (`bip_utils`) on a full
phrase-to-Solana-address derivation. So a NO MATCH from this oracle is a certified negative
under the Phantom default convention (path `m/44'/501'/0'/0'`, empty passphrase).

| # | Hypothesis / check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|---|
| 1 | The escrow is still funded and unspent | 1 account | `getBalance` on `api.mainnet-beta.solana.com` | 834,000,000 lamports (0.834 SOL), unspent, at slot 476456864 | n/a, direct chain read | 2026-12-02 |
| 2 | The Phantom derivation convention the page names is reproducible | the derivation itself | SLIP-0010 ed25519 implemented here, checked against two official vectors and cross-checked against `bip_utils` | reproduced exactly; `--selftest` passes | yes: official SLIP-0010 and BIP-39 vectors re-found, plus independent-library agreement | 2026-12-02 |
| 3 | The QR code resolves to an author channel | 1 QR | OpenCV `QRCodeDetector` on the image | `https://www.youtube.com/watch?v=QhXQo-h0lwc` (a numbers-station audio) | yes: decoder reproduced from the published image | 2026-12-02 |
| 4 | The low-contrast overlay texts are simple ciphers | 5 strings | ROT13 and string reversal | `uryyb jbeyq`->"hello world"; `qva lbh sbyybj gur yvax?`->"din you follow the link?"; reversed "Not your keys, not your coins"; rotated Xhosa "this means nothing" (decoy); `5HueCGU8...` = the famous example WIF prefix (whale decoy) | yes: transforms are deterministic and reproduced in code | 2026-12-02 |
| 5 | The image published is the one analysed | 1 file | SHA-256 of the fetched PNG | `bf21291e567e0fc1687b6de75443694eaaefefaf94d6d1a0d5ea5f711bd8faad`, 1536x1024 | n/a, hash recorded | 2026-12-02 |

## What this establishes

- The puzzle is live and the derivation path is pinned, so the folder now has a certified
  oracle where it had none. Its only prior ranked lead ("establish the derivation
  convention") is closed.
- Two of the image's loudest strings are decoys by the author's own hint structure: the
  rotated Xhosa phrase reads "this means nothing", and the Base58 string is the single most
  reproduced example Bitcoin private key, which the whale hint warns leads to the wrong
  place.

## What remains (not a negative, an unfinished read)

The twelve words have not been assembled. The data channels that plausibly carry them are
transcribed in `data/puzzle4-elements.json`: a 6x11 word-search grid, two binary blocks (one
carrying a deliberate non-binary digit), a numbers-station audio behind the QR, two rows of
planetary symbols, printed coordinates and numeric sequences, and the cat/Gemini and
moon/"as above so below" reflection motifs. Several are deliberately noised, matching the
"do not believe everything you see" hint. `analysis/leads.md` maps each of the twelve hints
onto these elements. Any assembled 12-word phrase goes through `tools/oracle.py`; a MATCH is
the only thing that counts.

## Update 2026-12-02: QR audio channel decoded

| # | Hypothesis / check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|---|
| 6 | The numbers-station audio behind the QR encodes data | 1 recording (221 s, spoken twice) | obtain the audio, read the spoken decimal groups as decimal ASCII code points | decodes exactly to "evident agenda" (`101 118 105 100 101 110 116 32 97 103 101 110 100 97`), identical on both repeats | n/a, deterministic decode, self-consistent across the two passes | 2026-12-02 |

**Reading.** "evident" and "agenda" are **not** BIP-39 words, so the audio is not two literal
seed words. It is a clue or checkpoint phrase (the QR sits beside the ROT13 line "did you
follow the link?"). Nearest BIP-39 words are "evidence" and "agent". Whether the phrase names
those two words, governs the order of the other channels' words, or is flavor inherited from
the original 2013 clip is unresolved. No seed phrase assembled; candidate count against the
escrow remains 0.

## Update 2026-12-02 (2): word-search sweep and the binary channel

| # | Hypothesis / check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|---|
| 7 | The 6x11 grid is a Caesar-shifted word-search holding BIP-39 words | 26 shifts x 8 directions x 66 start cells, contiguous-letter and digit-skipping rays, word lengths 3-8 | enumerate every shift and ray, match every substring against the BIP-39 English wordlist | no coherent word set at any shift: the best shift yields a single isolated 4-letter word (`pond` at shift 11, `team` at shift 12), consistent with chance | yes: the matcher does fire on real BIP-39 words when present (it returns the isolated hits above), so a near-empty result is a true negative, not a broken matcher | 2026-12-02 |

**Binary channel (unresolved, likely partly decoy).** The cyan centre-left block is four rows
of roughly 9 bits; read as 8-bit ASCII they give non-words (`R r ` x`-type bytes), and the
rows carry a deliberate stray non-binary digit (the "do not believe everything you see" hint).
A more promising reading is that the blocks encode **11-bit BIP-39 word indices** (2048 = 2^11,
and this is a 12-word BIP-39 seed), but the image renders the bits too faintly to extract the
exact 11-bit values reliably in this environment: both contour and column-projection digit
segmentation fail on the low-contrast `0` rings. Extracting these indices needs either a
cleaner render of the image or careful manual pixel work. No seed assembled; candidate count
against the escrow remains 0.

## Update 2026-12-02 (3): keyed shifts and prime positions on the grid

| # | Hypothesis / check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|---|
| 8 | The 6x11 grid is a Vigenere text keyed by the audio phrase or another page word | 9 keys (EVIDENT, AGENDA, EVIDENTAGENDA, AGENDAEVIDENT, MIRROR, BITCOIN, SOLANA, PERSEPHONE, MOONLIGHT) x encrypt and decrypt, then every ray in 8 directions, words of 4 to 8 letters | apply the key over the grid letters in reading order, match rays against BIP-39 | 0 coherent word sets; one chance word (`cost`) under SOLANA | yes: the same matcher fires on real BIP-39 words when present (`cost`, and `pond`/`team` in row 7) | 2026-12-02 |
| 9 | Hint 7: the grid letters at prime positions of the flattened grid carry the words | positions 2,3,5,...,61 (18 picks), 26 Caesar shifts | pick, shift, match BIP-39 words of 3 or more letters | the picks `D?D19ODFCDS2CA1P0E` contain digits and a `?`, and no shift gives a word | n/a, structural: too few letters to hold 12 words | 2026-12-02 |

The grid stays unexplained by every simple operation tried. It may be a decoy layer.
