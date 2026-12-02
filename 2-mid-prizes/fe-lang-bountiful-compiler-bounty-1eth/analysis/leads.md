# Leads (full notes)

The "Open leads, ranked" section of the folder's `README.md` shows the ranked list; this file
carries the full notes behind each entry. Order leads by cost to test, then by expected value.

## 1. Re-audit the hand-written data in each challenge

- **Cost**: hours
- **What it is**: every challenge encodes the same rules twice, once in its move logic and
  once in a table or a set of offsets written out by hand. The current contracts store the
  adjacency table as decimal digits packed into a `u256` (`1 + 4 * 1000 + 666 * 1000000 + ...`,
  with 666 as the marker for a missing neighbour), the 2D variant recomputes row and column
  from an index, and the packed variants address 4 bit fields inside one word. Each of those
  is a place where a single wrong constant could make the deployed behaviour diverge.
- **Why it ranks here**: it needs no build and no chain access, and the material is about 1,000
  lines in a public repository.
- **What would confirm it**: an input where a contract accepts a move that the reference rules
  in `tools/oracle.py` reject, or where the two disagree on the resulting board.
- **What would kill it**: a line by line reconciliation of all 7 tables against the reference
  adjacency, with the offsets recomputed rather than read.
- **Status**: partly done 2026-12-02. The deployed `GameBitboard` table was read from the chain
  and matches the grid on all 16 entries, and the deployed bytecode of all 7 contracts agrees
  with the reference on 11,275,600 moves (see `tested.md`), which covers the adjacency data of
  every contract behaviourally. A source line by line read of the tables is still open but
  now has a low prior.

## 2. Differential testing against a reference implementation

- **Cost**: hours
- **What it is**: build the workspace with fe 26.1.0 and Foundry as my guide
  describes, then drive both a locally deployed challenge and `tools/oracle.py` with the same
  random sequences of `moveField` calls, comparing all 16 fields after every call. Include
  calls that should revert, since a missing revert is as much a finding as a wrong board.
- **Why it ranks here**: it covers the compiler as well as the contract, which lead 1 does
  not, at the cost of a build and a test harness. It has not been run publicly against the
  current deployment.
- **What would confirm it**: any divergence between the contract and the reference after the
  same call sequence.
- **What would kill it**: nothing kills it outright. A large sample without divergence bounds
  the defect to the parts of the compiler that these 7 contracts do not exercise, which is
  useful to state with the sample size.
- **Status**: done on the deployed bytecode instead of a local build, 2026-12-02: 0 divergence
  in 11,275,600 moves and 282,534 `isSolved()` calls over the 7 contracts, with planted-fault
  witnesses (`tested.md`). What it does not cover: constructs the 7 contracts never run, and
  anything that needs a real lock. The authors ship the same kind of test
  (`test/ExploitSearch.t.sol` in the bountiful repository), so a repeat of the random-walk
  idea is low value; the remaining room is the compiler itself.

## 3. Rebuild the two contracts Sourcify does not cover

- **Cost**: hours
- **What it is**: `GameBitboard` (`0x5E987b6aADD4DFC2236D21edE6D07feb04350b06`) and
  `GameTrait` (`0x85b4d0B32b8a285111c244E52524B642f1A5ccFE`) are the two deployed contracts
  with no verified source on Sourcify, while the other 6 match. Compile them from the tagged
  repository with the pinned compiler and compare the runtime bytecode with the deployed code.
- **Why it ranks here**: it is bounded and mechanical, and it either removes a gap in what a
  hunter can trust or shows that the deployed code differs from the published code, which
  would itself be the finding.
- **What would confirm it**: a byte difference between the local build and the deployed
  runtime code that is not explained by metadata or constructor arguments.
- **What would kill it**: a byte for byte match, or a later Sourcify verification by the
  author.
- **Status**: open, and blocked in my sandbox: the pinned compiler cannot be downloaded or built
  there (release downloads and the crate registry are refused). It needs a machine with fe 26.1.0.
  The behavioural test above is a partial substitute for these two contracts, since it ran
  their deployed bytecode, but a byte comparison against a local build is still the only way
  to learn whether what is deployed is what is published.

## 4. Attack the registry rather than a game

- **Cost**: hours
- **What it is**: the prize logic sits in `claim(address)`. It requires an active lock owned
  by the caller, marks the challenge closed before calling `isSolved()` on it, and then sends
  the prize with a raw call that forwards the remaining gas to the caller. The registry also
  holds 1 ETH against 7 challenges registered at 0.25 ETH each, and keeps every lock deposit.
- **Why it ranks here**: it is the smallest contract in the system and the only one that moves
  money, but the ordering already follows checks, effects, interactions, so this is a reading
  exercise rather than a known weakness.
- **What would confirm it**: a call sequence where the registry pays without the challenge
  reporting a solve, or pays twice for one challenge.
- **What would kill it**: a full reading of the registry source against its compiled output,
  covering the lock accounting and the two raw calls.
- **Status**: open

Registry read, 2026-12-02 (no defect found, not certified): I read `registry.fe` end to end.
`claim` closes the challenge before the external `isSolved()` call and pays after it, the lock
and challenge words pack and unpack consistently (`Lock` is claimer << 96 plus a 96-bit block,
`Challenge` is the open bit plus the prize at bit 128), only the admin can register a challenge
so the `isSolved()` target is never attacker controlled, `lock` refuses while a lock is
active, and re-entry from the prize transfer finds the challenge closed. The negative is a
reading, not a run, so it is uncertified.
