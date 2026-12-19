# Tested hypotheses, full ledger

Summary table is in the README. This file has the full detail behind each row.
Every sweep below used a witness protocol: candidate lists known in advance to
belong to the swept set (one per corner of the search space, so no quarter of
the space could be silently skipped) were added to the target set before the
run, and their addresses had to be recovered for the negative to count.

## P1 -- full words from the 5 planted sentences (2026-08-15)

Set: full words from the 5 planted sentences only, 6-words-from-video /
6-words-from-post partition, anchors `dutch` at position 1, `parrot` at the
last position, position 5 in {`fog`, `cloud`}, both possible positions of
`fork`, free order otherwise.

2,413,152,000 candidate lists enumerated, 150,822,000 passing the BIP39
checksum (6.25%, matching the expected 1-in-16 rate), derived and compared on
a rented 43-core server. Witness: 4 planted candidates, one per corner of the
space (both `fog`/`cloud` branches crossed with both `fork` positions), all 4
recovered. Rate: 11,807 derivations/second sustained across 40 processes.
Cost: $0.56. Result: 0 match.

## G1 -- same words, `fork` not required as a literal match (2026-08-15)

Set: the P1 word pool without treating `fork` as a required literal word (a
paraphrase reading), 3,500 candidate subsets, 79,391,851 derivations, run on
one rented GPU. Witness: 4 planted candidates, one per corner, all 4
recovered. Rate: 654,436 derivations/second. Duration: 121 seconds. Result: 0
match. This closes the paraphrase reading of `fork` under these anchors: since
`fork` is spoken and spelled letter by letter in the source video, a literal
match is the better-supported reading regardless.

## R1 -- word pool extended with page and video metadata (2026-08-15)

Set: the 5-sentence word pool plus metadata words recovered from the blog
post's own tags (`season`, `market`, `fork`, `round`, from the archived 2020
HTML footer "Tagged... ethereum fork, round") and from the challenge video's
title and hook line ("top", "update", "winter", "finish"), 6/6 partition,
anchors as above, `fork` required, both `fog`/`cloud` branches. 158,670
candidate subsets, 3,384,362,972 derivations, one rented GPU. Witness: 6
planted candidates, all 6 recovered. Rate: 648,936 derivations/second.
Duration: 87 minutes. Result: 0 match.

## R2 minus R1 -- same pools, the 6/6 partition constraint dropped (2026-08-15)

Set: R1's word pools without the 6-words-per-source partition, restricted to
the candidate subsets not already covered by R1 (54,030 of R2's 193,800
total). 1,225,433,776 derivations. Witness: 6 planted candidates, all 6
recovered. Rate: 757,684 derivations/second. Duration: 27 minutes. Result: 0
match. Combined with R1, this makes the full R2 set (metadata-extended pool,
`fork` required, any split between the 2 sources) entirely negative.

## S1 -- blog contributes exactly A1 plus A2, wide video-side pool (2026-08-15)

Set: the post side fixed to exactly the 6 words of sentences A1 and A2 plus
`fiber` (the reading that the post alone supplies exactly 6 words), the video
side drawn from a pool of 56 candidate words (sentences, metadata, natural
inflections, and template text), `parrot` and `fork` anchored, both
`fog`/`cloud` branches. 51,039 candidate subsets, 1,157,541,475 derivations.
Witness: 6 planted candidates, all 6 recovered. Rate: 758,383
derivations/second. Duration: 25 minutes. Result: 0 match.

## R1b -- R1 extended with natural word inflections (2026-08-15)

Set: R1's word pool plus grammatical inflections of already-included words
(for example "hunt" and "health" alongside "hunter" and "healthy"), 6/6
partition, `fork` on the post side, same anchors. 490,776 candidate subsets,
10,752,000,393 derivations, one rented GPU (shared part of the time with
another job). Witness: 6 planted candidates, all 6 recovered. Rate: 668,827
derivations/second. Duration: 4 hours 28 minutes. Result: 0 match.

## Cumulative, metadata-extended era (G1 through R1b, plus P1)

16,749,552,467 candidate derivations across the 6 sweeps above, all negative,
every sweep individually witnessed. This covers: the 5 planted sentences'
words, confirmed metadata words from the blog post's tags and the video's
title and hook line, natural grammatical inflections of those words, both
partition and no-partition readings of the 6-and-6 split, and every free
ordering under the confirmed anchors. It does not cover connecting words
(prepositions, articles), substrings of longer words, or metadata beyond the
tags, title and hook line already identified.

## RO1 -- the complete reading-order model over the full recovered 2020 text (2026-08-20)

Contributed. This is the first sweep to define its space by a closed form and
then enumerate exactly that count, so the coverage claim is checkable rather
than asserted.

Hypothesis: all 12 elements are whole words appearing in the recovered 2020
written surfaces, 6 from the video side and 6 from the post side, and the
elements keep the order in which they are written. The 3 anchors are fixed as
already established: `dutch` at position 1, `fog` at position 5, `parrot` at
position 12. `fork` appears only in the post's tag "ethereum fork", which has
no position in running prose, so it is given a free slot among the post's 6.

Word pool, built from the archived 2020 text and its metadata, not from the 5
planted sentences alone: 39 dictionary words on the video side, 83 on the post
side, 106 distinct across both.

Space, closed form. All counts are exact integers, no rounding:

```
video word sets   = C(25,2)*C(2,2) + C(25,3)*C(2,1) = 300 + 4,600 = 4,900
templates         = C(3,2)*C(6,2) = 45  for the (2 before fog, 2 after) shape
                    C(3,3)*C(6,1) = 6   for the (3 before fog, 1 after) shape
video pairs       = 300*45 + 4,600*6 = 13,500 + 27,600 = 41,100
post word sets    = C(18,3) = 816
fork slot choices = 5
arrangements      = 41,100 * 816 * 5 = 167,688,000
checksum-valid    = 10,484,919
```

Method: enumerate all 167,688,000 arrangements in 3,264 units, filter by the
BIP39 checksum in stdlib, derive every survivor at `m/44'/60'/0'/0/0` and
compare against the escrow address.

Script: `tools/sweep_reading_order.py`, which re-enumerates the identical space
in 816 larger units (1 per post word set) without the novelty banding the
original run used to order its units. `--size` prints the closed form and
checks that the layout enumeration reproduces it. `--selftest` verifies the
wordlist digest, measures the checksum acceptance rate on a real unit, and
plants a candidate then requires the pipeline to recover it. Enumeration and
the checksum filter are stdlib, so both of those run without `bip_utils`;
derivation is delegated to `tools/oracle.py`. On a hit the phrase is written to
a file and deliberately not printed to the log.

Certification. The enumerated arrangement count equals the closed form to the
unit, in all 7 novelty bands separately and in total. Duplicate arrangements
across units: 0. The observed checksum pass rate is 6.254 percent against a
predicted 6.25 percent, which is the independent check that the enumeration and
the checksum filter agree. A known-answer test was run on the derivation engine
before and after: `abandon` 11 times plus `about` derives
`0x9858EfFD232B4033E47d90003D41EC34EcaEda94`, on both the fast engine and a
separate reference engine, with 0 disagreements between the two over the whole
run. A synthetic witness was planted in each unit that could hold one and
recovered through the identical pipeline: OK 1,062, SKIP 2,202 (units whose
shape admits no witness), NONE 0.

Result: 10,484,919 derivations, **0 match**.

Rate: measured 207 to 497 derivations/second on 2 CPU cores, so about 14 hours
of elapsed time here. The same space is about 13 seconds at the 792,000
derivations/second rate this repository's earlier sweeps were run at. The space
is small; the point of this sweep is that it is now closed and witnessed, not
that it was expensive.

## RO2 -- the same reading-order model extended to substrings (2026-08-20)

Contributed. A bounded probe of lead 2, not a closure of it.

Hypothesis: as RO1, but the pool also admits substrings of longer written words
where the substring is itself a dictionary word.

Space: 9,334,500 arrangements, 582,725 checksum-valid derivations. Same
anchors, same order constraint, same witness protocol.

Result: 0 match.

This does **not** close lead 2. It covers only the substrings already listed in
`analysis/leads.md` under the reading-order constraint. The free-order
substring space named in that lead is about 2.8x10^11 derivations and remains
open.

## What RO1 changes about the remaining space

Reading order was the assumption that made any of this searchable. With it
dropped, the same pool and the same 3 anchors give:

```
C(38,4) = 73,815          free choice of the 4 unplaced video words
C(82,3) = 88,560          free choice of the 3 unplaced post words
9!      = 362,880         free arrangement of the 9 unanchored positions
arrangements   = 73,815 * 88,560 * 362,880 = 2.3722x10^15
checksum-valid = 1.4826x10^14
```

At 792,000 derivations/second that is 5.9 years on one GPU. At 12,600
derivations/second, the rate 64 rented CPU cores would give, it is 373 years.
Both figures are quoted so that nobody prices this the way an earlier private
estimate did, which put the same space at 9.1x10^9 arrangements and concluded
that a weekend of rented CPU would cover it. That estimate was low by a factor
of about 2.6x10^5.

The consequence for this folder's ranking: the 2 open sweep leads, liaisons and
substrings, are together about 0.2 percent of the free-order space. They are
worth running because they are cheap, not because covering them would leave
much behind. If the phrase is not in them, no amount of rented compute reaches
the rest. What remains after them is a reading problem, so the leads have been
re-ordered to put reading first.

One sharper result from inside the reading-order model, offered as evidence
rather than as a conclusion. With `fog` at 5 and `parrot` at 12 and order
preserved, the 4 free video words must split k of them before `fog` and m of
them between `fog` and `parrot`, with k+m=4 and k at most 3. Only 2 dictionary
words lie between `fog` and `parrot` in the video text, `lake` and `also`, so m
is at most 2, which forces (k,m) to be (2,2) or (3,1) and therefore forces at
least one of `lake` or `also` into the phrase. RO1 covers 100 percent of that
space and is negative. So either the pool is incomplete on the video side, or
order is not preserved. Those are the only 2 options left inside this model,
and lead 1 is the cheaper of the 2 to test.

## Earlier, smaller sweeps (pre-metadata, dates not individually re-timestamped
in the source record, all prior to 2026-08-15)

- Text reading order (in-source order, contiguous halves, on a strict then a
  widened word pool): 99,335 lists across 36 reading paths. Result: 0 match.
- Every interleaving of the 2 source word sets on the strict pool: 5.4 million
  candidates, only 3 possible reading paths tested. Result: 0 match.
- All 5 candidate word sets with every internal ordering allowed: tested,
  result 0 match, count not separately recorded.
- A posteriori likelihood-ordered search: started, interrupted before
  completion (not a negative, an abandoned run).
- Closing the 6-plus-6 budget by a likelihood-ratio rule, 4 candidate sets:
  91,865 lists, 0 match. This method's 2 strongest supporting words
  ("whisper", "impose") were later found to come from an unconfirmed prefix
  rule, not a validated one, so this negative's supporting logic is weaker
  than it looked at the time.
- A uniformity test of whether the hint words are unusually common in the
  BIP39 dictionary: statistical power 0.023, too low to support any
  conclusion.
- A test for planted list words hidden in the ordinary, non-absurd prose of
  the 2 texts: z = +0.52, p = 0.34, no signal detected.

## What none of this has tested

1. Text shown on screen in the challenge video. The author names this as a
   channel in his own spoken rules for the challenge, at 5:22 to 5:38 of
   .../w4mpiuBP_aY: the words "could be you know written in the video on the
   screen so read carefully". Every sweep in this file, including RO1 and RO2,
   draws its pool from the description, title, tags and post body only. No
   frame of the video image has been read. This is the largest untested channel
   and it is not a sweep, it is a reading task.

2. Free ordering over the full recovered pool. Sized above at 1.4826x10^14
   derivations. Open and not purchasable.

3. Substrings under free ordering, about 2.8x10^11 derivations. The liaison
   free-order sweep, about 1.9x10^10 derivations, was executed as sweep C1
   below (0 match), so the connecting-words part of this is now closed and only
   the substring part remains.

4. Derivation paths other than `m/44'/60'/0'/0/0`. Every sweep in this file
   uses the MetaMask default first account. The escrow is stated to be a
   MetaMask wallet, so this is the right first guess, but a phrase already
   enumerated and rejected at index 0 would also have been rejected at index 1.
   Re-checking the already-enumerated survivors at
   `m/44'/60'/0'/0/1`, `m/44'/60'/0'/0/2`, `m/44'/60'/1'/0/0` and
   `m/44'/60'/2'/0/0` costs about 28 percent of the original derivation work,
   because the seed is already computed and only the child key derivation
   repeats.

5. Material outside the 2 published texts and their metadata.

A correction to what this section used to say. It attributed to the author an
example of a list word hidden inside a longer written word, specifically a word
nested inside its own negation formed with the prefix "im-". Reading the comment
thread directly shows that example was written by the reader asking the
question, not by the author. The author's own example in that reply is "usa" for
"united states", an abbreviation in a hint, and he adds that the challenge text
"wikk have corect word". See `clues/author-posts.md` for both replies in full.
The substring mechanism is still possible; it is just not author-stated, and the
lead resting on it has been demoted accordingly.

## C1 -- pool extended with short connecting words, fog-only, GPU (2026-08-23)

Contributed by salikkhann (PR #13). Executes and closes the connecting-words
lead (README lead 2).

Set: anchors `dutch`/1, `fog`/5 (`cloud` dropped per the R1 sourcing
correction, issue #10), `parrot`/12; `fiber` and `fork` required members on
the post side; 6/6 video/post partition; free words drawn from the full
content-word pools PLUS the short connecting words from the planted
sentences and metadata ("there", "will", "also", "you", "more", "can",
"then", "only", "because", "like"); all 12 words distinct, 9! free orders,
1-in-16 BIP39 checksum filter.

822,640 set-pairs x 9! = 298,519,603,200 lists enumerated; 18,657,475,200
passing the checksum, derived and compared via the repo's own
`engines/bip39_passphrase_engine.cu` (PBKDF2-HMAC-SHA512 -> BIP32
m/44'/60'/0'/0/0 -> keccak256) on a rented Modal L40S. Overlap with the
prior metadata-era sweeps reconstructed at 571.5 million derivations
(3.06%), so roughly 96.9 percent of this space had never been tested.

Rate: 986,965 derivations/second sustained, measured row-fed through the
full sweep path before the run. Witness: per-chunk protocol -- every
2,000-set-pair chunk carried the real escrow plus 2 planted candidates
(first valid row of set-pair 0 and of set-pair 822,639) as simultaneous
targets; a chunk whose planted witnesses were not recovered aborts the run
with exit 3 rather than reporting a negative. The generator was validated
against the folder oracle (40/40 canonical, zero invalid-checksum rejects)
and the engine's known-answer tests before any measurement; the validation
protocol caught and fixed one real generator bug (a wrong 128-of-132-bit
checksum slice) pre-run. Cost: about 11 dollars across three resumable
segments (one segment interrupted by a local network loss and resumed from
its volume checkpoint, repeating only one partial chunk). Result: 0 match
across all 822,640 set-pairs -- 18,657,475,200 derivations.

## RO1 on alternative paths and extra-word variants (issue #18, Bayols, 2026-09-26)

Six sweeps contributed by Bayols in
[issue #18](https://github.com/floflo777/open-crypto-puzzles/issues/18), all no match. Same
anchors and pools as `data/reading-order-pool.json` (dutch at 1, fog at 5, parrot at 12). Every
run passed a self-test first: the canonical `abandon ... about` vector, agreement with
bip_utils, and a planted witness recovered through the real enumeration. The scripts
(`tools/sweep_paths.py`, `tools/sweep_coins.py`, `tools/sweep_postword.py`) import the
enumeration from `tools/sweep_reading_order.py` unchanged; their `--selftest` was re-run
here on 2026-09-26 (all OK, witnesses recovered on every path and every extra word).

| Hypothesis | Space | Method | Result | Witness | Date |
| --- | --- | --- | --- | --- | --- |
| RO1 on 7 paths: `/0/0` to `/0/4`, `1'/0/0`, `2'/0/0` (lead 3) | 167,688,000 arrangements, 10,484,919 checksum-valid, all 7 paths | `sweep_paths.py`, one PBKDF2 per candidate then 7 derivations | 0 match | yes, planted witness on each path | 2026-09-26 |
| RO1 plus one free video-side slot from atom, link, basic, token, dash (lead 1) | 1,741,140,000 arrangements, 108,817,960 valid | `sweep_coins.py`, default path | 0 match | yes | 2026-09-26 |
| RO1 plus one free video-side slot from build, ready | 696,456,000 arrangements, 43,524,282 valid | `sweep_coins.py`, default path | 0 match | yes | 2026-09-26 |
| RO1 plus one free video-side slot from donor, stay, until, win | 1,392,912,000 arrangements, 87,064,878 valid | `sweep_coins.py`, default path | 0 match | yes | 2026-09-26 |
| RO1 plus a free post-side floater "hard" | 125,766,000 arrangements, 7,863,418 valid | `sweep_postword.py`, default path | 0 match | yes | 2026-09-26 |
| RO1 plus a free post-side floater "minimum" | 348,228,000 arrangements, 21,763,738 valid | `sweep_postword.py`, default path | 0 match | yes | 2026-09-26 |

What this rules out: the RO1 space on the alternative derivation paths (lead 3), and the
extra-word variants above at `m/44'/60'/0'/0/0`. What it does not rule out: anything outside
the RO1 reading-order model, checksum-invalid phrases (only valid candidates were derived),
and the other paths for the extra-word sweeps. Speed was about 1,000 derivations per second
per core; the paths sweep took about 13 minutes on 22 workers. The connecting-words lead
(about 1.36e10 derivations) needs a GPU PBKDF2 implementation.

## Round tag and the full on-screen and spoken word list (2026-10-07)

Two sweeps on the RO1 model, both at `m/44'/60'/0'/0/0`, both negative.

| Hypothesis | Space | Method | Result | Witness | Date |
| --- | --- | --- | --- | --- | --- |
| RO1 plus `round` as a free post-side word. `round` is the post's second planted tag (it exists on no other post on the site), so like `fork` it has no reading position; RO1 dropped it because "Round" precedes `dutch` in the prose | 125,766,000 arrangements, 7,860,627 valid | `sweep_postword.py --words round`, 4 CPU cores, 2,475 derivations/second, 53 minutes | 0 match | yes: `--selftest` planted a candidate containing `round` and recovered it | 2026-10-07 |
| RO1 plus one free video-side word from every word in `data/video-onscreen-words.json` not already swept as a floater: 181 words (109 on screen, 110 spoken, 27 in both, minus the 13 tested on 2026-09-26) | 63,029,268,000 arrangements, 3,939,345,650 valid | `floater_gen.c` (C enumerator, checksum filter) feeding `engines/bip39_passphrase_engine.cu` through `floater_gpu.py`, 1 rented A100, 425,386 derivations/second, 154 minutes | 0 match | yes: 3 planted targets per unit (first, random, last valid row, addresses derived on the CPU) found at exactly the expected rows in all 816 units; the run aborts on any miss | 2026-10-07 |

Certification of the GPU sweep. Before the run, `floater_gpu.py --crosscheck` compared the C
enumerator with `sweep_coins.scan_unit` on 4 units (first, second, middle, last) with 5 floater
words: identical valid candidates in identical order. On 2 full units it reproduced the closed
form, 77,241,750 arrangements per unit, at a checksum pass rate of 0.0625. The same check ran again
inside the GPU job, followed by the engine's known-answer test (`abandon` x11 `about` found at row
100 of a 256-row batch). Per-unit closed form: 85,350 video arrangements x 5 fork slots x 181 words.

What this closes: lead 1's 219-word extension under the one-free-video-slot reading, and the
`round` tag as a floater. What it does not close: 2 or more of these words in the same phrase
(about 90 times larger), these words on the post side, other derivation paths for these two
sweeps, and anything outside the RO1 reading-order model.

## Video tags and the challenge video's comment section, 2026-12-02

Neither is a sweep; both are reads of a channel nobody had read. Both are recorded because a
negative here changes which leads remain.

| Hypothesis | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|
| The challenge video's YouTube tags contain a BIP-0039 word absent from every swept pool | 10 tags, 13 distinct tokens | read `og:video:tag` and the `keywords` list from the live page (Firecrawl) and from the Wayback capture of 2020-06-13, identical in both; tokenised, intersected with the wordlist, minus the words in `data/reading-order-pool.json` and `data/video-onscreen-words.json` (`tools/check_video_tags.py`) | 0 new word. The only dictionary word is `top` (from "top altcoins"), already swept. Lead 5 is closed | yes: the same code on the post's tags (archived 2020-05-28) re-finds `fork` and `round`, and a planted word is reported as new | 2026-12-02 |
| The author answered solver questions in the challenge video's comments with structural information not in this folder | the whole comment section: 62 top-level comments (YouTube's 138 counts replies too) and 32 of the 33 comments that have replies, 14 creator-authored replies in all, 9 of them about the puzzle | YouTube comment data, `author_is_creator` true only | Yes, 5 new author statements, quoted in `clues/author-posts.md`: only written words are needed; "12 words, might be couple added on top to be harder"; right order; import into MetaMask | n/a, a read, not a search | 2026-12-02 |

Scope. The tags are the 10 on the page; YouTube shows tags only through the page source, so
this is what the page serves, and the 2020-06-13 capture is the earliest I could reach (4
months after publication). The comment read is complete for the top-level comments and for replies
but one: the single reply thread not read is under a spam comment. A messaging-app recovery-scam
advertisement from one account was posted under four threads that I did read; I ignored it.
The author wrote no reply in any thread read after the first batch. The quote
solvers attribute to him about "hunter" and "hunt" is not on this video, so it is
unverified; it may be on a hint video or on the blog post. Several 2026 solvers report searches
of their own (one claims 2.5 trillion combinations on 4 GPUs with the confirmed words plus 18
video and 23 post words; another 1.75 billion on a CPU), all negative; these are unverified
claims by people I cannot identify and I give them no weight beyond showing the same space has
been covered elsewhere. Replies by other people are not evidence of
what the author meant; one such reply, signed by its writer as another solver, makes claims
(decoys, fixed positions) that are not the author's.

## The hint 5 video's comment section, 2026-12-02

| Hypothesis / check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|
| The author answered the "exact and order" question (about "hunter" giving "hunt") under a hint video | hint 5 video `ZjBJKooVmuE`: 27 top-level comments, 9 reply threads opened (every one that carried a puzzle question or was addressed to the author; the other 6 of the 15 threads with replies, on DeFi chat and greetings, were not opened); mining-guide video `03wXiMczCXk`: newest 20 of 229 comments plus the pinned author thread (10 of 11 replies) | read through the public comment listing, keep the rows where `author_is_creator` is true | not found: no such reply in anything read. Two author replies not previously on record were found (see `clues/author-posts.md`): all keywords are "under the video and [in the] blog post" (my reading of his Latvian), and "Last hint" | yes: the same reader returned the author's already-known "usa" and "necceseraly" replies in the first thread, so the filter does return his text when it is there | 2026-12-02 |

Scope. The statement that all keywords sit under the video and in the post supports the written
channel set and counts against the spoken channel; it leaves on-screen words open, the very point
a reader asked and he left unanswered. It does not change any search space by itself. The
unread parts: 209 top-level comments of the mining-guide video, the blog post's own comments
if any, and the other hint videos.

## Free-order sweeps on a 29-word content pool (issue #38, profesor1234 / Boris, 2026-10-18)

Four sweeps contributed in [issue #38](https://github.com/floflo777/open-crypto-puzzles/issues/38),
all no match. Pipeline: CPU enumerate plus BIP39 checksum, CUDA PBKDF2-HMAC-SHA512 x2048, CPU BIP32
`m/44'/60'/0'/0/0` plus keccak256. Engine certified before each run (canonical `abandon` x11 `about`
vector on CPU and device, `abandon` x12 checksum-rejected, 171/171 differential SHA-512 cases,
planted-key end to end, btcrecover cross-check). Every run reports exact work-unit coverage and
recovered one genuine planted witness per corner. Not re-run here; recorded as contributed with the
witness protocol and coverage audit as described. Anchors `dutch`/1, `fog`/5, `parrot`/12 throughout;
pool of 29 is the content words of the 5 planted sentences plus blog tag slugs plus the video title
and hook, minus anchors and floats.

| Sweep | Checksum-valid executed | Result | Witness |
| --- | --- | --- | --- |
| B-POSS: `fiber`+`fork`+`possible` required, free position, 6 more ordered from the pool (space P(9,3)*P(29,6) = 172,375,257,600) | 10,773,378,819 | 0 match, 42.3 h | 3/3 |
| B-CLOUD-A: `fog`/5, floats `fiber`/`fork`/`cloud` | 10,773,355,757 | 0 match, 49.6 h | 3/3 |
| B-CLOUD-B: `cloud`/5, floats `fiber`/`fork`/`fog` | 10,773,538,507 | 0 match, 48.5 h | 2/2 |
| B-FRAMES: `fiber`+`fork` required, post side 3 of 14, video side 4 of 9 (`build` `share` `atom` `link` off frames), 6/6 partition | 1,040,162,282 derivations | 0 match (also at indices 0 to 4) | 4/4 |

B-POSS probes README lead 4 (substrings) under free order, which RO2 does not cover; its 29-word
pool contains no substring words, so it is disjoint from every prior sweep and is about 4 percent of
the 2.8e11 free-order substring space. B-CLOUD-A/B close both orientations of the `fog`/`cloud`
question and are consistent with the existing retirement, not a reopening. B-FRAMES is the free-order
counterpart to Bayols (issue #18) on a narrower pool. None of these touch the 77 dictionary words
outside the pool of 29.

## The video tags have no earlier archive, and the open multi-slot sweep is sized, 2026-12-09

Neither row is a sweep. The first closes the one gap the 2026-12-02 tags read left open; the
second replaces the community's "about 90 times larger" estimate for the remaining open lead
with an exact count, and applies the author's "only written words" ruling to it.

| Check | Space | Method | Result | Witness | Date |
|---|---|---|---|---|---|
| Is there a capture of the challenge video page from before the 2020-06-13 Wayback snapshot, which could carry different YouTube tags? | all 2020 captures of `youtube.com/watch?v=w4mpiuBP_aY` | Wayback CDX index query for the watch URL across 2020, collapsed by digest | No. The earliest capture is `20200613044150`; the three 2020 captures all post-date it by seconds or days. The tags cannot be read any closer to the 2020-02-12 publish date than the snapshot `tools/check_video_tags.py` already uses. Lead 5 is closed with no remaining archive to check | n/a, an index read | 2026-12-09 |
| Exact size of the one open sweep lead: RO1 with two free video slots drawn from the on-screen word list ("two or more on-screen words in one phrase") | see closed form below | `tools/size_multislot.py`, which reuses `sweep_coins.video_layouts` and chooses two floater slots instead of one | not a result; a sizing. Over the 181-word list it is 5,066,489,736,000 arrangements (316,655,608,500 checksum-valid), which is the "about 90 times larger" the ledger named (80 times the one-floater run). Restricting the list to the 109 on-screen written words, per the author's "only written words" reply, gives 1,830,654,302,400 arrangements and 114,415,893,900 valid derivations | yes: with one floater slot the same code reproduces the committed one-floater count 63,029,268,000 for N=181 to the unit (`--selftest`) | 2026-12-09 |

Closed form for the two-floater model (`tools/size_multislot.py`):

```
video arrangements per floater pair = 38,115   (same occupied-slot templates as the
                                                 one-floater model, two of the four free
                                                 video slots chosen as floaters)
floater words                       = N*(N-1)   (ordered distinct pair into the two slots)
post word sets                      = C(18,3) = 816
fork slot choices                   = 5
arrangements = 38,115 * N*(N-1) * 816 * 5
  N = 181 :   5,066,489,736,000 arrangements,   316,655,608,500 checksum-valid
  N = 109 :   1,830,654,302,400 arrangements,   114,415,893,900 checksum-valid
```

At the 425,386 derivations/second the 2026-10-07 run measured on a rented A100, the 109-word
version is about 75 hours, roughly three days on one such card, and the 181-word version about
nine days. This is bounded compute, but it is multi-day paid GPU time, not a CPU job: with
N = 109 and t set to two hours, the AGENTS.md rule asks for a constraint that shrinks N, and the
written-only ruling is the only one found. It cuts the space by a factor of 2.77 against the
181-word list but does not bring it into CPU range. No sweep was run; this box has 4 CPU cores
and no GPU, and I did not spend on rented compute.

The escrow was re-checked on 2026-12-09 and is still funded and unspent: balance
8.612541554265619929 ETH, nonce 7 (via `tools/check_escrows.py`, drpc.org). The nonce is
unchanged from the 2026-08-16 check, so the author has not moved the key since.

## Post-tag, omitted-prose, and 2-post RO1 sweeps across all 7 MetaMask paths (2026-12-18/19)

Sharded across 12 8-vCPU containers (8-lane AVX2 PBKDF2-HMAC-SHA512 + libsecp256k1 + Keccak-256),
checking all 7 MetaMask derivation paths (`m/44'/60'/0'/0/{0..4}`, `m/44'/60'/1'/0/0`,
`m/44'/60'/2'/0/0`) per checksum-valid candidate. Before running, the engine passed `--selftest`
(all 8 PBKDF2 lanes matched OpenSSL `PKCS5_PBKDF2_HMAC` byte-for-byte; canonical `abandon` x11
`about` derived `0x9858effd232b4033e47d90003d41ec34ecaeda94`). Every shard planted its own
in-shard `m/44'/60'/2'/0/0` witness from `unit_start` (cross-checked against `bip_utils`),
recovered it through the real enumeration loop (`witness_hits=1`), and verified exact closed-form
arrangement count (`count_ok=1`). Sweep B (`round`) reproduced the committed 2026-10-07 count of
`7,860,627` checksum-valid derivations to the single integer.

| Hypothesis | Shards | Arrangements | Checksum-valid (x7 paths) | Result | Witness | Avg rate/job | Date |
| --- | --- | ---: | ---: | --- | --- | ---: | --- |
| A: RO1 + `season` or `market` as free post-side tag floater | 3 | 251,532,000 | 15,721,467 (110,050,269 checks) | 0 match | 3/3 OK | 6,399.9 d/s | 2026-12-19 |
| B: RO1 + `round` as free post-side tag floater (all 7 paths) | 2 | 125,766,000 | 7,860,627 (55,024,389 checks) | 0 match | 2/2 OK | 5,184.7 d/s | 2026-12-19 |
| C: RO1 + `please`, `this`, `post`, or `have` as free post-side floater | 4 | 503,064,000 | 31,448,944 (220,142,608 checks) | 0 match | 4/4 OK | 9,393.7 d/s | 2026-12-19 |
| D: RO1 + 2 free post-side floaters from `{round,season,market,hard}` + `fork` + `fiber` + 1 prose word | 3 | 266,328,000 | 16,638,515 (116,469,605 checks) | 0 match | 3/3 OK | 6,388.6 d/s | 2026-12-19 |
| E: RO1 with `fiber` floating across all 5 non-anchor post slots (alongside `fork`) | 8 | 670,752,000 | 41,928,278 (293,497,946 checks) | 0 match | 8/8 OK | 8,343.0 d/s | 2026-12-19 |
| F: RO1 + `sure` or `favorite` (omitted post-`parrot` video words) as free video-side floater | 8 | 696,456,000 | 43,526,911 (304,688,377 checks) | 0 match | 8/8 OK | 8,302.7 d/s | 2026-12-19 |

Cumulative across sweeps A through F (28 8-vCPU shards, 5.61 total job-hours):
`2,513,898,000` arrangements, `157,124,742` checksum-valid derivations, `1,099,873,194`
address checks across all 7 MetaMask paths, `28/28` witnesses OK, `0` match. Wave 1 finished
within 1,104.1 seconds max elapsed time; Wave 2 finished within 910.0 seconds max elapsed time.
Before running Wave 2, Unit 0 of sweep F reproduced `tools/sweep_coins.py` (`853,500`
arrangements, `53,347` checksum-valid derivations) to the single integer, and both modes'
`m/44'/60'/2'/0/0` witness addresses matched `bip_utils`.
Note: an earlier local 4-core run of `season,market` (`PID 372415`) exited after its `tee` pipe
closed without recording final `DONE` stats; it is superseded by the certified 3-shard run above.

## Free-order GPU sweeps: MetaMask & legacy ETH paths, repeated words, and external floaters (2026-12-19)

Run on NVIDIA RTX PRO 6000 Blackwell GPUs using the repo's unmodified
`engines/bip39_passphrase_engine.cu` (`check_mnemonics_eth_multi`) fed by an on-GPU Lehmer
permutation + 16-byte SHA-256 checksum compaction kernel (`1.53M` to `1.87M` derivations/second
per GPU depending on derivation depth). Every job ran a pre-sweep GPU known-answer test (`abandon`
x11 `about` matching CPU), an exact CPU-vs-GPU valid-count cross-check on Set 0 (`22,636 == 22,636`),
and 2 in-shard planted witnesses (first valid candidate of the first and last set) per path
derived independently on CPU (`38/38` witnesses recovered across all 19 path-runs, `count_ok=1`
on every run).

| Sweep | Space (anchors `dutch`/1, `parrot`/12; `fiber`+`fork` required; free 9! order) | Arrangements | Checksum-valid derivations | Rate | Elapsed | Witness | Result |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| G1 (`p1tags_7paths`) | `V={expect,easy,lake,sing,song,goat}`, `P={round,cattle,forest,wood,rib,roast,dinner,fresh,season,market}`, both `fog`/5 and `cloud`/5, all 7 MetaMask paths (`0..4`, `1'`, `2'`) | 9,144,576,000 | 571,582,536 (81,654,648 x 7 paths) | 1,538,953 d/s | 371.4s | 14/14 OK | 0 match |
| G2 (`p1tags_dups`) | Same `P1+tags` pool (`fog`/5, `/0/0`), allowing 1 repeated word anywhere in the 12-word phrase (15,375 deduplicated multisets) | 3,783,024,000 | 236,421,070 | 1,532,714 d/s | 154.2s | 2/2 OK | 0 match |
| G3 (`vfloat`, 2 GPUs) | Planted `V` (3 of 6) + 1 external video word from 62 words (all 31 omitted 2020-06-13 YT description words + 31 non-UI on-screen words), planted `P` (3 of 8), `fog`/5, `/0/0` | 25,198,387,200 | 1,574,957,304 | 1,540,210 d/s | 511.4s max | 4/4 OK | 0 match |
| G4 (`pfloat`) | Planted `V` (4 of 6), planted `P` (2 of 8) + 1 external blog word from all 74 remaining BIP-0039 words in the 2020-05-28 blog post, `fog`/5, `/0/0` | 11,136,061,440 | 695,981,675 | 1,540,021 d/s | 451.9s | 2/2 OK | 0 match |
| G5 (`legacy_paths`) | Same `P1+tags` pool (both `fog`/5 and `cloud`/5) across 8 legacy/alternative ETH paths: `m/44'/60'/0'/{0..4}` (4-level Ledger/MEW), `m/44'/60'/0'` (3-level), `m/44'/60'/1'/0`, and `m/44'/60'/0'/1/0` (internal/change) | 10,450,944,000 | 653,237,184 (81,654,648 x 8 paths) | 1,699,147 d/s avg | 384.5s | 16/16 OK | 0 match |

Cumulative for G1 through G5: `59,712,992,640` arrangements, `3,732,179,769` checksum-valid
derivations (~0.66 total GPU-hours), `38/38` witnesses OK, `0` match.

What this closes: free-order `P1+tags` across all 7 MetaMask paths and 8 legacy/alternative ETH
paths (both `fog` and `cloud`), free-order `P1+tags` with a single repeated word, and any single
external word from the entire 2020 blog post (all 74 other BIP-0039 words) or 62 video
description/on-screen words combined with the 5 planted sentences under free order.

## 4-anchor (`fiber` at position 4) GPU sweeps (2026-12-19)

Hypothesis: Hint 4 (`"key word number four"`) fixes `fiber` at position 4 alongside `dutch`/1,
`fog`/5, `parrot`/12, with `fork` floating across the remaining 8 open slots (`8! = 40,320`
arrangements per 8-word set). Run on NVIDIA RTX PRO 6000 Blackwell GPUs using the same
`engines/bip39_passphrase_engine.cu` (`m/44'/60'/0'/0/0`) fed by an on-GPU Lehmer `8!` + SHA-256
compaction kernel (`1.51M` to `1.53M` derivations/second). Pre-sweep `GPU_KAT` verified both
`abandon` x11 `about` (`0x9858effd232b4033e47d90003d41ec34ecaeda94`) and the synthetic 4-anchor
vector `dutch fork lake fiber fog sing song goat cattle round forest parrot`
(`0x02f8ac1f8aa779f3f1aab5c061fea61206f331c4`).

| Tier | Space (anchors `dutch`/1, `fiber`/4, `fog`/5, `parrot`/12; `fork` required; `8!` order) | Sets | Arrangements | Checksum-valid derivations | Rate | Witness | Result |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| `tier0` | `V_TIGHT` (9 video words: 6 planted + `update,winter,top`) choose 4, `B_TIGHT` (10 blog words) choose 3 | 15,120 / 15,120 | 609,638,400 | 38,096,725 | 1,513,117 d/s (25.2s) | `XCHECK 2591==2591`, 2/2 OK | 0 match |
| `bonus_all6v` | All 6 standout video words fixed (`fog,parrot,lake,sing,song,goat`) + all `C(67,3)` triples from the 67-word blog pool (including 2 or 3 prose/liaison words) | 47,905 / 47,905 | 1,931,529,600 | 120,697,267 | 1,525,814 d/s (79.1s) | `XCHECK 2591==2591`, 2/2 OK | 0 match |

Certified total for `tier0` and `bonus_all6v`: `2,541,168,000` arrangements, `158,793,992`
checksum-valid derivations, `4/4` witnesses OK, `0` match.

Partial (stopped early, uncertified for the remaining tail): `tier1_blog` sets `[0, 102912)/221130`
(`4,149,411,840` arrangements, `259,339,938` valid, `XCHECK 2486==2486`, `wit0` OK, `0` match) and
`tier1_video` sets `[0, 164352)/292320` (`6,626,672,640` arrangements, `414,178,532` valid,
`XCHECK 2520==2520`, `wit0` OK, `0` match).

## Additional primary-source audits (2026-12-18 to 2026-12-19)

- **Escrow re-check**: `0x9C2F44EFAd0c1E852a09dF9939e6DaF061140CaF` remains funded-unspent
  (`balance_wei=8612541554265619929`, `nonce=7` via `eth.drpc.org`). All 7 outgoing transactions
  and the 10 ETH funding tx carry empty calldata (`0x`). One incoming 2026-10-15 tx
  (`0xfe3d0b81...`) carries a solver's question to the author.
- **Channel-wide comment scan (34 additional videos + Hint 5 remaining threads + Hint 4)**:
  Located the previously unverified `"They have to be exact  and order."` quote on
  `MDuz3L3IX9o` (2020-07-27), plus unrecorded author replies on `-MeIaPdVJjA`, `K5h2H9y49Ww`,
  `r0pUPbePNcU`, and `XFDijlLYr48` (quoted verbatim in `clues/author-posts.md`). No Hint 6 in
  descriptions through April 2025 (`rmHDu_mJVVE`, `P7txDXvzWAc`).
- **Bitcointalk (`u=2337246`, 240 posts from 2019-2023)**: only `topic=5225392` (2020-02-12)
  mirrors the blog post text, without tags.
- **Archived 2020-05-28 blog HTML, comments (4 comments, 0 author replies), and `10-eth-challenge.jpg`**:
  No zero-width stego, no trailing bytes after `FFD9` in the JPEG, and no hidden micro-text.
- **Word-by-word audit of `yt_20200613.html` vs `data/reading-order-pool.json`**: `video_pre_fog`
  and `video_between_fog_and_parrot` cover 100% of BIP-0039 words before `parrot`; the only 10
  omitted words lie after `parrot` (`can, sing, song, then, goat, make, sure, like, favorite,
  already`), of which `sure` and `favorite` were absent from `data/video-onscreen-words.json` as well.
- **1080p full-frame forensic inspection of `w4mpiuBP_aY.mp4` (all 10,779 frames at 25 fps, 2026-12-19)**:
  0 sub-second or subliminal flashes across all 10,779 frames; MP4 container metadata clean. The
  only manually edited text overlay in the entire video is green `"Sponsor Challenge"` at
  4:55.56-4:59.92 (`sponsor` already swept in RO1 and G4). Every unusual on-screen token in
  `data/video-onscreen-words.json` (`brave`, `mask`, `reveal`, `atom`, `link`, `basic`, `token`,
  `dash`, `liquid`, `pair`, `spike`, `panda`, `build`) was visually verified at 1080p as incidental
  Brave, YouTube, CryptoCompare, or Google UI chrome or standard outro montage text.


