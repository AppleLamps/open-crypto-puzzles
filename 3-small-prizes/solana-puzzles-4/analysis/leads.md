# Leads (full notes): Solana Puzzles #4

The target is a 12-word BIP-39 phrase that derives, under Phantom's default convention, to
`DmDBmb7AEm6xRxkoBYq1mJYqsZP263gmXB53zA2dqjne`. The oracle (`tools/oracle.py`) is certified,
so the whole problem is now reading the twelve words out of the image and its linked audio.

The author gives twelve hints on the page. They are short clue lines (paraphrased here to
stay inside the repository's QA rules; read them verbatim on the puzzle page, linked from the
README). Below, each hint is mapped onto the image element it most plausibly governs. This is
the structure to work, not a solution.

## The twelve hints, mapped to elements

1. **Backwards reveals clarity.** The reflection instruction. Governs the reversed text
   ("Not your keys..."), the inverted "AS ABOVE / SO BELOW" emblem, the 180-degree Xhosa
   phrase, and the mirror-drawn purple string `3VMNQE1X`. Apply a flip/reversal before reading
   a mirrored channel.
2. **The answer is in the stars.** Points at the two rows of planetary/alchemical symbols
   and/or the astronomical emblem (sun, moons, galaxy). Candidate: symbols -> planet names or
   their ordinal positions.
3. **Find the X on the map.** The printed coordinates `13 37'N 00 42'E` (a point in Niger),
   and the compass. A map lookup likely yields one word (a place name) or a number.
4. **Half of the truth hides in the other half.** A split/pairing instruction. Pairs with the
   Gemini (twins) medallion and "spins twice". Likely: two halves of a string combine, or every
   other character is read.
5. **Hidden in the cat's eyes.** Inspect the cat statue's eyes at full resolution; a value or
   glyph may be embedded there. Not yet examined pixel-by-pixel.
6. **The circle of 13 spins twice.** ROT13 applied twice (= identity) is a red herring, so
   "spins twice" more likely means ROT13 on a channel plus a second rotation, or the compass
   "13 degrees" used twice. ROT13 is already confirmed in-image (hint-free tutorial "hello
   world").
7. **Primes are the selector.** Prime-indexed positions (2,3,5,7,11,...) of some string or of
   the word-search grid are the ones that count. The left-edge sequence `2, 8, 10, 16, 32` is
   a candidate index list (note: those are not primes, so it may be a decoy or a different
   selector).
8. **From darkness to light, shift the letters.** A Caesar shift, probably on the word-search
   grid (dark background -> readable letters). The shift amount may be 13 (the recurring
   number) or come from another element.
9. **Do not hunt the whale; it is the wrong place.** Confirmed: the Base58 string
   `5HueCGU8rMjxEXxiPuD5Du...` is the most famous example Bitcoin WIF key. It is a decoy. Do
   not derive from it.
10. **What remains when you remove what both share.** Set difference / XOR of two overlapping
    channels, most likely the two binary blocks, or two near-identical digit strings (e.g. the
    left-edge number against the true 2^128).
11. **Do not believe everything you see.** Decoy marker. Confirmed decoys so far: the Xhosa
    phrase ("this means nothing"), the whale WIF, the altered 2^128 digit run, and the stray
    non-binary `4` inside the cyan binary block.
12. **Read between the lines.** The word-search grid read along a non-obvious direction
    (columns, diagonals, or every other row), after the shift from hint 8.

## Open leads, ranked

1. **Transcribe the numbers-station audio behind the QR** (minutes once fetched). Spoken
   numbers are a clean channel; under the image's own `1=1..5=5` map and A1Z26 they likely
   give one or more words directly. Confirm: words that the oracle accepts in combination with
   the others.
   - 2026-12-02 update: the video metadata is now pulled (yt-dlp works through the proxy). The
     video is `QhXQo-h0lwc`, "Numbers Station - Persephone 2 3", a **pre-existing public clip**
     uploaded 2013-06-08 by "maintenance tunnels" (221 s, described "A mysterious numbers
     station transmission", tags: numbers station / creepy / unexplained). So the author did
     not record it; they reused it, and the clue is the spoken number groups and/or the title
     "Persephone 2 3". It has no captions, so there is no transcript to pull.
   - **DONE, 2026-12-02**: the audio was obtained (supplied by the human; YouTube 403s the
     media CDN to this datacenter IP). The station speaks decimal numbers in groups, twice and
     identically. Read as decimal ASCII the groups
     `101 118 105 100 101 110 116 32 97 103 101 110 100 97` decode to **"evident agenda"**.
   - **What it is**: neither "evident" nor "agenda" is a BIP-39 word, so the audio is **not two
     literal seed words**. It reads as a clue/checkpoint phrase, which fits its placement (the
     QR sits next to the ROT13 line "did you follow the link?"). Nearest BIP-39 cousins are
     "evidence" and "agent", but mapping the phrase to those is unproven. Open question: does
     "evident agenda" govern the *order* of the other words ("agenda" = sequence, "evident" =
     given plainly), or is it flavor inherited from the original 2013 clip? Do not treat it as
     solved seed words.
2. ~~**Solve the 6x11 word-search under a Caesar shift**~~ **(done 2026-12-02: negative).** The
   full sweep (26 shifts x 8 directions, contiguous and digit-skipping rays) found no coherent
   BIP-39 word set, only isolated chance words (`pond`, `team`). The grid is not a plain
   Caesar word-search; a different operation governs it (Vigenere, a positional pick under the
   primes / "read between the lines" hints, or it is a decoy layer). See `analysis/tested.md`.
3. **Read the binary blocks as 11-bit BIP-39 indices** (now the key open lead). BIP-39 indices
   are exactly 11 bits (2048 = 2^11) and this is a 12-word BIP-39 seed, so the blocks most
   plausibly encode word indices, not ASCII (ASCII gives non-words). **Blocked in this
   environment**: the image renders the binary too faintly for reliable automated bit
   extraction (the low-contrast `0` rings defeat both contour and column-projection
   segmentation), and manual reading leaves the exact 11-bit values uncertain. Needs a cleaner
   render, or a careful human bit-by-bit transcription, then grouping into 11-bit indices
   (watch for the deliberate stray non-binary digit, a decoy). The two blocks may combine by
   XOR first (hint 10, "remove what both share").
4. **Pixel-inspect the cat's eyes and the envelopes** (minutes). Hint 5 is explicit. A
   full-resolution look at those regions may surface a number or two-letter code.
5. **Map coordinates and symbols to single words** (minutes each). The coordinates may name a
   place; the planetary symbols may name planets. Each likely contributes one word.
6. **Assemble and test** (seconds per candidate). As words accumulate, test partial-anchored
   combinations through `tools/oracle.py --wordlist PATH`. The BIP-39 checksum filter (built
   in) rejects most wrong orderings for free. A MATCH ends it; hand the phrase to the human,
   who sweeps.

## What this container could and could not do

- Did: verify the escrow by RPC, decode the QR, certify the oracle, decode the ROT13/reversal
  texts, transcribe the word-search grid, hash the image.
- Could not: reach YouTube to transcribe the numbers station (egress blocked, as in the
  Guntis folder). That is the cleanest remaining channel and is the top lead for a machine
  that can fetch it.
