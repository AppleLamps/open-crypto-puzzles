"""Local EVM harness around the DEPLOYED bytecode of the Fe bountiful round 3 challenges.

The code and layout come from snap.json (eth_getCode / eth_getStorageAt on mainnet).
The lock validator (slot 0) is replaced by a stub that always succeeds, exactly like the
upstream DummyLockValidator(false) used in the authors' own tests, so moveField can be
driven without the 0.01 ETH lock.
"""
import json, os
from pyrevm import EVM, AccountInfo
from Crypto.Hash import keccak

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = json.load(open(os.path.join(HERE, "snap.json")))

STUB = "0x00000000000000000000000000000000000057b1"   # validator stub, code = STOP
CALLER = "0x00000000000000000000000000000000000c0ffe"

SOLVED = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0]
START = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0]

LAYOUT = {  # how each deployed contract stores the board
    "Game": "map", "Game2D": "cells", "GameEnum": "cells", "GameNested": "cells",
    "GameTrait": "cells", "GameBitboard": "packed", "GameMonadic": "packed",
}
SEL = {}


def k256(b):
    h = keccak.new(digest_bits=256)
    h.update(b)
    return h.digest()


def sel(sig):
    return k256(sig.encode())[:4]


def w(n):
    return int(n).to_bytes(32, "big")


def pack(board):
    return sum(v << (4 * i) for i, v in enumerate(board))


def unpack(p):
    return [(p >> (4 * i)) & 0xF for i in range(16)]


class Game:
    def __init__(self, name):
        self.name = name
        self.kind = LAYOUT[name]
        self.addr = SNAP[name]["address"]
        self.evm = EVM()
        code = bytes.fromhex(SNAP[name]["code"][2:])
        self.evm.insert_account_info(self.addr, AccountInfo(code=code))
        self.evm.insert_account_info(STUB, AccountInfo(code=bytes([0x00])))
        self.evm.insert_account_info(CALLER, AccountInfo(balance=10**24))
        self.evm.insert_account_storage(self.addr, 0, int(STUB, 16))
        # every storage slot that is not the board is copied from chain (e.g. the Bitboard moves map)
        for slot, val in SNAP[name].get("moves", {}).items():
            self.evm.insert_account_storage(self.addr, int(slot), int(val))
        self.two_d = (name == "Game2D")
        self.mv = sel("moveField(uint256,uint256)") if self.two_d else sel("moveField(uint256)")
        self.is_solved_sel = sel("isSolved()")
        self.get_sel = sel("getBoard(uint256,uint256)") if self.two_d else sel("getBoard(uint256)")

    # -- storage ---------------------------------------------------------
    def _slot_for_map(self, i):
        return int.from_bytes(k256(w(i) + w(0)), "big")

    def set_board(self, board):
        if self.kind == "cells":
            for i, v in enumerate(board):
                self.evm.insert_account_storage(self.addr, 1 + i, v)
        elif self.kind == "packed":
            self.evm.insert_account_storage(self.addr, 1, pack(board))
        else:
            for i, v in enumerate(board):
                self.evm.insert_account_storage(self.addr, self._slot_for_map(i), v)

    def set_raw_packed(self, value):
        assert self.kind == "packed"
        self.evm.insert_account_storage(self.addr, 1, value)

    def board(self):
        if self.kind == "cells":
            return [self.evm.storage(self.addr, 1 + i) for i in range(16)]
        if self.kind == "packed":
            return unpack(self.evm.storage(self.addr, 1) & ((1 << 64) - 1))
        return [self.evm.storage(self.addr, self._slot_for_map(i)) for i in range(16)]

    def raw_slot1(self):
        return self.evm.storage(self.addr, 1)

    # -- calls -----------------------------------------------------------
    def call(self, data, value=0):
        try:
            out = self.evm.message_call(CALLER, self.addr, calldata=data, value=value, gas=3_000_000)
            return True, bytes(out)
        except Exception as e:  # revert / halt
            return False, str(e).encode()[:80]

    def move(self, idx):
        if self.two_d:
            data = self.mv + w(idx // 4) + w(idx % 4)
        else:
            data = self.mv + w(idx)
        return self.call(data)

    def move_raw(self, a, b=None):
        data = self.mv + w(a) + (w(b) if b is not None else b"")
        return self.call(data)

    def solved(self):
        ok, out = self.call(self.is_solved_sel)
        assert ok, ("isSolved reverted", out)
        return int.from_bytes(out, "big") == 1

    def get(self, i):
        data = self.get_sel + (w(i // 4) + w(i % 4) if self.two_d else w(i))
        ok, out = self.call(data)
        return int.from_bytes(out, "big") if ok else None


# ---- reference semantics -------------------------------------------------
def ref_move(board, idx):
    if not (0 <= idx <= 15) or 0 not in board:
        return False, board
    e = board.index(0)
    r1, c1 = divmod(e, 4)
    r2, c2 = divmod(idx, 4)
    if abs(r1 - r2) + abs(c1 - c2) != 1:
        return False, board
    nb = list(board)
    nb[e], nb[idx] = board[idx], 0
    return True, nb
