#!/usr/bin/env python3
"""Run the deep, canonical perft counts and check them to the last digit.

These are the slow ones (millions to hundreds of millions of nodes in pure
Python), kept out of the standard unittest run.  Run all of them:

    python perft_deep.py

or a single position by name:

    python perft_deep.py startpos
"""

import sys
import time

from chess_perft import Board

# name -> (FEN, depth, expected_nodes)
DEEP = {
    "startpos":  ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                  6, 119060324),
    "kiwipete":  ("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
                  5, 193690690),
    "position3": ("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
                  6, 11030083),
    "position4": ("r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
                  5, 15833292),
    "position5": ("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
                  5, 89941194),
}

ORDER = ["startpos", "kiwipete", "position3", "position4", "position5"]


def run_one(name):
    fen, depth, expected = DEEP[name]
    t0 = time.perf_counter()
    got = Board.from_fen(fen).perft(depth)
    dt = time.perf_counter() - t0
    ok = got == expected
    print("%-10s d%d: %13d  expected %13d  %s  (%.1fs)"
          % (name, depth, got, expected, "OK" if ok else "MISMATCH", dt))
    return ok


def main(argv):
    names = argv if argv else ORDER
    all_ok = True
    for name in names:
        if name not in DEEP:
            print("unknown position %r; choose from %s" % (name, ", ".join(ORDER)))
            return 2
        all_ok &= run_one(name)
    print("ALL OK" if all_ok else "SOME MISMATCHED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
