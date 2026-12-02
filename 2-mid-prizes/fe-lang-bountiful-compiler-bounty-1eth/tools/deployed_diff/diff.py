"""Differential test of one DEPLOYED Fe round-3 challenge against the reference 15-puzzle.
usage: python3 diff.py <ContractName> [--quick]  ->  prints one JSON line, exit 0 always.
Any divergence is recorded with its inputs; zero divergences is the (witnessed) negative.
"""
import sys, json, random, time, itertools
from harness import *

name = sys.argv[1]
quick = "--quick" in sys.argv
N_RANDOM = 3000 if quick else 40000
BFS_CAP = 3000 if quick else 60000
rng = random.Random(0xF3 ^ hash(name) & 0xFFFF)
g = Game(name)
div = []          # recorded divergences
cnt = {}


def note(kind, **kw):
    if len(div) < 25:
        div.append(dict(kind=kind, **kw))
    cnt["divergences"] = cnt.get("divergences", 0) + 1


def check_move(board, idx, label):
    g.set_board(board)
    ok, nb = ref_move(board, idx)
    gok, _ = g.move(idx)
    after = g.board()
    cnt["moves"] = cnt.get("moves", 0) + 1
    if gok != ok:
        note("accept/reject", label=label, board=board, idx=idx, ref=ok, got=gok)
    elif after != nb:
        note("board", label=label, board=board, idx=idx, ref=nb, got=after)
    if g.solved() != (after == SOLVED):
        note("isSolved-after-move", board=board, idx=idx, after=after)
    return after


def rand_perm():
    b = list(range(16))
    rng.shuffle(b)
    return b


t0 = time.time()

# ---- A: projection-exhaustive: empty position x target index x tile value x 3 random rests
for e in range(16):
    for idx in range(16):
        if idx == e:
            continue
        for v in range(1, 16):
            for _ in range(3):
                rest = [x for x in range(1, 16) if x != v]
                rng.shuffle(rest)
                board = [0] * 16
                board[e] = 0
                board[idx] = v
                it = iter(rest)
                for i in range(16):
                    if i not in (e, idx):
                        board[i] = next(it)
                check_move(board, idx, "A")
cnt["A_done"] = True

# ---- B: random permutations x every index 0..15
for _ in range(N_RANDOM):
    board = rand_perm()
    for idx in range(16):
        check_move(board, idx, "B")
cnt["B_boards"] = N_RANDOM

# ---- C: isSolved exactness
def solved_check(board, label):
    g.set_board(board)
    cnt["isSolved_calls"] = cnt.get("isSolved_calls", 0) + 1
    if g.solved() != (board == SOLVED):
        note("isSolved", label=label, board=board, got=not (board == SOLVED))

solved_check(SOLVED, "solved")
for i in range(16):                       # every single-cell edit, every raw value 0..15
    for v in range(16):
        if v != SOLVED[i]:
            b = list(SOLVED); b[i] = v; solved_check(b, "edit")
for i, j in itertools.combinations(range(16), 2):   # every swap
    b = list(SOLVED); b[i], b[j] = b[j], b[i]; solved_check(b, "swap")
solved_check(START, "start")
for _ in range(N_RANDOM):
    b = rand_perm() if rng.random() < 0.5 else [rng.randrange(16) for _ in range(16)]
    solved_check(b, "random")
if g.kind == "packed":                    # garbage above bit 64 must not make a wrong board 'solved'
    for junk in (1, 1 << 64, 1 << 128, (1 << 256) - 1 - ((1 << 64) - 1)):
        g.set_raw_packed(pack(START) | junk)
        if g.solved():
            note("isSolved-highbits-START", junk=hex(junk))
        g.set_raw_packed(pack(SOLVED) | junk)
        cnt.setdefault("solved_with_junk_high_bits", []).append(bool(g.solved()))

# ---- D: malformed index / calldata. Reference: the EVM zero-pads calldata, so idx = first word.
E14 = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 0, 14]       # empty at 14, tile at 15 movable
BIG = [16, 17, 31, 32, 63, 64, 255, 256, 2**16 + 15, 2**32 + 15, 2**64 + 15, 2**64 + 13,
       2**128 + 15, 2**128 + 13, 2**255 + 15, 2**256 - 1, 2**256 - 17, 2**256 - 2]
for idx in BIG:
    g.set_board(E14)
    ok, _ = g.move_raw(idx) if not g.two_d else g.move_raw(idx, 3)
    if ok or g.board() != E14:
        note("big-index-accepted", idx=hex(idx), board=g.board())
    g.set_board(E14)
    if g.two_d:
        ok, _ = g.move_raw(3, idx)
        if ok or g.board() != E14:
            note("big-col-accepted", idx=hex(idx), board=g.board())
        ok, _ = g.move_raw(idx, idx)
        if ok or g.board() != E14:
            note("big-rowcol-accepted", idx=hex(idx), board=g.board())
cnt["D_big_indices"] = len(BIG)

base = g.mv
legal = (w(3) + w(3)) if g.two_d else w(15)           # moves tile at idx 15 into empty cell 14
variants = {
    "exact": legal,
    "trailing1": legal + b"\x01",
    "trailing31": legal + b"\xff" * 31,
    "trailing32": legal + b"\x00" * 32,
    "trailing33": legal + b"\xab" * 33,
    "short_by1": legal[:-1],
    "short_by16": legal[:-16],
    "no_args": b"",
}
for label, args in variants.items():
    g.set_board(E14)
    ok, _ = g.call(base + args)
    after = g.board()
    padded = (args + b"\x00" * 64)
    if g.two_d:
        row, col = int.from_bytes(padded[:32], "big"), int.from_bytes(padded[32:64], "big")
        ridx = row * 4 + col if row <= 3 and col <= 3 else 99
    else:
        ridx = int.from_bytes(padded[:32], "big")
    rok, rnb = ref_move(E14, ridx)
    cnt.setdefault("D_variant_outcomes", {})[label] = ("accepted" if ok else "reverted")
    if ok and after != rnb:
        note("calldata-variant-board", label=label, got=after, ref=rnb)
    if not ok and after != E14:
        note("calldata-variant-reverted-but-changed", label=label, got=after)
# value-bearing call to a non-payable function must not change the board beyond a legal move
g.set_board(E14)
ok, _ = g.call(base + legal, value=1)
cnt["D_value_call"] = "accepted" if ok else "reverted"
if ok and g.board() != ref_move(E14, 15)[1]:
    note("value-call-board", got=g.board())

# random selectors / garbage must never change storage
def storage_fp():
    fp = [g.evm.storage(g.addr, s) for s in range(0, 20)]
    fp += [g.evm.storage(g.addr, g._slot_for_map(i)) for i in range(16)]
    return fp
g.set_board(START)
fp0 = storage_fp()
known = {g.mv, g.is_solved_sel, g.get_sel}
changed = 0
for _ in range(1500 if not quick else 200):
    s = bytes(rng.randrange(256) for _ in range(4))
    if s in known:
        continue
    data = s + bytes(rng.randrange(256) for _ in range(rng.choice((0, 1, 31, 32, 33, 64, 100))))
    g.call(data, value=rng.choice((0, 0, 1)))
    if storage_fp() != fp0:
        changed += 1
        note("random-selector-changed-storage", data=data.hex()[:80])
        g.set_board(START)
cnt["D_random_selector_calls"] = 1500 if not quick else 200
cnt["D_random_selector_changed_storage"] = changed

# ---- E: BFS over the REAL reachable space from the deployed start board.
#        every one of the 16 indices is replayed at every state; isSolved must stay false.
from collections import deque
seen = {tuple(START)}
q = deque([tuple(START)])
depth = {tuple(START): 0}
states = 0
while q and states < BFS_CAP:
    b = list(q.popleft())
    states += 1
    g.set_board(b)
    if g.solved():
        note("REACHED-SOLVED-STATE", board=b, depth=depth[tuple(b)])
    for idx in range(16):
        ok, nb = ref_move(b, idx)
        g.set_board(b)
        gok, _ = g.move(idx)
        after = g.board()
        cnt["bfs_moves"] = cnt.get("bfs_moves", 0) + 1
        if gok != ok or after != nb:
            note("bfs-divergence", board=b, idx=idx, ref=nb, got=after)
        if g.solved():
            note("REACHED-SOLVED-STATE", board=after)
        if ok and tuple(nb) not in seen:
            seen.add(tuple(nb)); depth[tuple(nb)] = depth[tuple(b)] + 1; q.append(tuple(nb))
cnt["bfs_states_expanded"] = states
cnt["bfs_max_depth"] = max(depth.values())
cnt["elapsed_s"] = round(time.time() - t0)
print(json.dumps(dict(contract=name, divergences=len(div) if not cnt.get("divergences") else cnt["divergences"],
                      first=div[:5], counts=cnt)))
