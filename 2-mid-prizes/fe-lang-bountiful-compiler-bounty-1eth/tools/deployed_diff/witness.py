"""Sensitivity witness: the differential comparison must FIND planted faults."""
import random, json
import harness
from harness import *

def ref_diag(board, idx):               # WRONG reference: also lets diagonal neighbours move
    if not (0 <= idx <= 15): return False, board
    e = board.index(0); r1,c1 = divmod(e,4); r2,c2 = divmod(idx,4)
    if abs(r1-r2)+abs(c1-c2) not in (1,2) or (abs(r1-r2)==2 or abs(c1-c2)==2): return False, board
    nb=list(board); nb[e],nb[idx]=board[idx],0; return True, nb

def compare(g, ref, boards):
    found=0
    for b in boards:
        for idx in range(16):
            g.set_board(b); ok,nb=ref(b,idx); gok,_=g.move(idx)
            if gok!=ok or g.board()!=nb: found+=1
    return found

rng=random.Random(1); boards=[]
for _ in range(300):
    b=list(range(16)); rng.shuffle(b); boards.append(b)

print("witness 1: wrong reference (diagonals allowed) -> divergences must be > 0 on every contract")
for name in LAYOUT:
    g=Game(name); f=compare(g, ref_diag, boards)
    clean=compare(g, ref_move, boards)
    print(f"  {name:13} planted-fault divergences={f:5d}   true-reference divergences={clean}")
    assert f>0 and clean==0

print("witness 2: fault written into the DEPLOYED GameBitboard moves table (15 gains the non-neighbour 7)")
g=Game("GameBitboard")
slot=int.from_bytes(k256(w(15)+w(0)),'big')
orig=g.evm.storage(g.addr,slot)
g.evm.insert_account_storage(g.addr,slot, 11 + 14*1000 + 7*1000000 + 666*1000000000)
b=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,0]            # empty at 15
b[7],b[15]=b[15],b[7]; b[7]=0; b[15]=8              # keep a valid permutation, empty at 7? use explicit board below
bd=[1,2,3,4,5,6,7,0,9,10,11,12,13,14,15,8]           # empty at 7 -> move idx? we need empty at 15, target 7
bd=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,0]          # empty at 15, tile 8 at index 7
g.set_board(bd); ok,nb=ref_move(bd,7); gok,_=g.move(7)
print(f"  reference accepts move 15<-7: {ok};  patched contract accepts: {gok};  board after: {g.board()[7]},{g.board()[15]}")
assert (not ok) and gok, "harness failed to see the planted adjacency fault"
g.evm.insert_account_storage(g.addr,slot,orig)
g.set_board(bd); gok,_=g.move(7)
print(f"  restored table accepts it: {gok}")
assert not gok
print("WITNESS OK: both planted faults detected, true reference clean on all 7")
