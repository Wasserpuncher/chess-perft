#!/usr/bin/env python3
"""Hermetic unittest suite for chess_perft.

The expected node counts are the canonical, published values from the Chess
Programming Wiki ("Perft Results").  They are reproduced here to the last
digit -- that is the whole proof of correctness.

Standard tests run all six positions to at least depth 4 (start position to
depth 5) and finish in a couple of minutes of pure Python.  The very deep
counts (start d6, Kiwipete d5, Pos3 d6, Pos4/5 d5) are gated behind the
environment variable PERFT_DEEP=1 because they are slow.
"""

import os
import unittest

from chess_perft import Board

# (name, FEN, {depth: expected_nodes})
POSITIONS = {
    "startpos": (
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
        {1: 20, 2: 400, 3: 8902, 4: 197281, 5: 4865609, 6: 119060324},
    ),
    "kiwipete": (
        "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1",
        {1: 48, 2: 2039, 3: 97862, 4: 4085603, 5: 193690690},
    ),
    "position3": (
        "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1",
        {1: 14, 2: 191, 3: 2812, 4: 43238, 5: 674624, 6: 11030083},
    ),
    "position4": (
        "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1",
        {1: 6, 2: 264, 3: 9467, 4: 422333, 5: 15833292},
    ),
    "position5": (
        "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8",
        {1: 44, 2: 1486, 3: 62379, 4: 2103487, 5: 89941194},
    ),
    "position6": (
        "r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10",
        {1: 46, 2: 2079, 3: 89890, 4: 3894594},
    ),
}

# Depths run by the standard (fast) suite.
STANDARD_DEPTH = {
    "startpos": 5,
    "kiwipete": 4,
    "position3": 4,
    "position4": 4,
    "position5": 4,
    "position6": 4,
}

DEEP = os.environ.get("PERFT_DEEP")


def _check(fen, depth, expected):
    return Board.from_fen(fen).perft(depth), expected


class PerftStandardTest(unittest.TestCase):
    """All six positions to their standard depth; runs in a few minutes."""

    def _run(self, name):
        fen, expected = POSITIONS[name]
        for depth in range(1, STANDARD_DEPTH[name] + 1):
            with self.subTest(position=name, depth=depth):
                got, want = _check(fen, depth, expected[depth])
                self.assertEqual(got, want,
                                 "%s d%d: got %d expected %d"
                                 % (name, depth, got, want))

    def test_startpos(self):
        self._run("startpos")

    def test_kiwipete(self):
        self._run("kiwipete")

    def test_position3(self):
        self._run("position3")

    def test_position4(self):
        self._run("position4")

    def test_position5(self):
        self._run("position5")

    def test_position6(self):
        self._run("position6")


class FenAndMoveTest(unittest.TestCase):
    def test_rejects_bad_active_color_and_rank_sizes(self):
        fen = POSITIONS["startpos"][0]
        for invalid in (fen.replace(" w ", " x "), fen.replace("/8/", "/7/", 1),
                        fen.replace("/8/", "/8p/", 1), fen.replace("/8/", "/", 1),
                        fen.replace("/8/", "/9/", 1), fen.replace("/8/", "/8/8/", 1),
                        fen.replace("RNBQKBNR", "RNBQKBN")):
            with self.subTest(fen=invalid), self.assertRaises(ValueError):
                Board.from_fen(invalid)

    def test_fen_roundtrip_counts(self):
        # A castling / en-passant rich position: depth-1 legal move count.
        b = Board.from_fen(POSITIONS["kiwipete"][0])
        self.assertEqual(len(b.generate_legal()), 48)

    def test_make_unmake_restores_position(self):
        fen = POSITIONS["kiwipete"][0]
        b = Board.from_fen(fen)
        snap_board = list(b.board)
        snap_state = (b.side, b.ep, b.castling, tuple(b.king_sq),
                      frozenset(b.pieces[0]), frozenset(b.pieces[1]))
        for m in b.generate_pseudo():
            undo = b.make(m)
            b.unmake(m, undo)
        self.assertEqual(b.board, snap_board)
        self.assertEqual(
            (b.side, b.ep, b.castling, tuple(b.king_sq),
             frozenset(b.pieces[0]), frozenset(b.pieces[1])),
            snap_state)

    def test_divide_total_matches_perft(self):
        b = Board.from_fen(POSITIONS["position3"][0])
        _, total = b.perft_divide(3)
        self.assertEqual(total, POSITIONS["position3"][1][3])


@unittest.skipUnless(DEEP, "set PERFT_DEEP=1 to run the slow deep perft tests")
class PerftDeepTest(unittest.TestCase):
    """The canonical deep counts -- slow, opt-in via PERFT_DEEP=1."""

    def test_startpos_d6(self):
        got, want = _check(POSITIONS["startpos"][0], 6, 119060324)
        self.assertEqual(got, want)

    def test_kiwipete_d5(self):
        got, want = _check(POSITIONS["kiwipete"][0], 5, 193690690)
        self.assertEqual(got, want)

    def test_position3_d6(self):
        got, want = _check(POSITIONS["position3"][0], 6, 11030083)
        self.assertEqual(got, want)

    def test_position4_d5(self):
        got, want = _check(POSITIONS["position4"][0], 5, 15833292)
        self.assertEqual(got, want)

    def test_position5_d5(self):
        got, want = _check(POSITIONS["position5"][0], 5, 89941194)
        self.assertEqual(got, want)


if __name__ == "__main__":
    unittest.main()
