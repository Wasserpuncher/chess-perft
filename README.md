# chess-perft

A **legal chess move generator** in pure, standard-library Python whose
correctness is proven by reproducing the canonical, published **perft** node
counts — to the last digit.

## What perft is

`perft(depth)` ("performance test") walks the full game tree from a position to
a fixed depth and counts the leaf nodes — i.e. the exact number of distinct
legal move sequences of that length. It is the accepted gold standard for
validating a chess move generator: the numbers for many reference positions
have been computed, cross-checked between independent engines, and published
(Chess Programming Wiki, *"Perft Results"*). If your generator gets castling,
en passant, promotion, pins, discovered checks or the en-passant pin edge case
even slightly wrong, the count diverges from the published value and you know
immediately.

That is the entire ethos of this project: *a claim that nothing checks will
eventually be false.* Perft is the independent check. Every number this
generator produces below matches the published reference exactly.

## Verified results

All numbers below are produced by this code and match the published Chess
Programming Wiki values exactly.

| Position   | d1 | d2   | d3    | d4      | d5        | d6        |
|------------|----|------|-------|---------|-----------|-----------|
| Startpos   | 20 | 400  | 8902  | 197281  | 4865609   | 119060324 |
| Kiwipete   | 48 | 2039 | 97862 | 4085603 | 193690690 | —         |
| Position 3 | 14 | 191  | 2812  | 43238   | 674624    | 11030083  |
| Position 4 | 6  | 264  | 9467  | 422333  | 15833292  | —         |
| Position 5 | 44 | 1486 | 62379 | 2103487 | 89941194  | —         |
| Position 6 | 46 | 2079 | 89890 | 3894594 | —         | —         |

FENs:

- Startpos: `rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1`
- Kiwipete: `r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1`
- Position 3: `8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1`
- Position 4: `r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1`
- Position 5: `rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8`
- Position 6: `r4rk1/1pp1qppp/p1np1n2/2b1p1B1/2B1P1b1/P1NP1N2/1PP1QPPP/R4RK1 w - - 0 10`

## Usage

```console
$ python chess_perft.py "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1" 5
4865609

$ python chess_perft.py --divide "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1" 2
...
Total: 191
```

`--divide` prints the per-move node counts (in UCI notation) for one ply, the
standard way to bisect a discrepancy against a reference engine.

As a library:

```python
from chess_perft import Board
Board.from_fen("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1").perft(4)
# 197281
```

## Tests

Standard suite — all six positions to at least depth 4, start position to
depth 5. Finishes in a couple of minutes of pure Python:

```console
$ python -m unittest -v
```

Deep, opt-in counts (start d6, Kiwipete d5, Pos 3 d6, Pos 4/5 d5) — slow, run
either of:

```console
$ PERFT_DEEP=1 python -m unittest -v      # deep tests included
$ python perft_deep.py                     # standalone runner, timed
$ python perft_deep.py startpos            # a single position
```

## How it works

- **0x88 board representation** (a 128-entry mailbox). A square is off-board
  iff `sq & 0x88 != 0`, which makes off-board rejection a single bitwise test.
- **Full legal move generation**: pawns (single/double push, captures,
  promotions to Q/R/B/N), knights, bishops, rooks, queens, king, **castling**
  (rights, empty squares, and king not moving into/through/out of check) and
  **en passant**.
- **Legality by make + attack test**: a pseudo-legal move is played, and it is
  legal iff the mover's own king is not attacked afterwards. This covers pins,
  discovered checks, and the awkward en-passant discovered-check case for free,
  because the resulting position is tested directly.
- **make / unmake** with an incremental undo record (captured piece, en-passant
  square, castling rights, king square) and per-color occupied-square sets, so
  each node is a small delta rather than a board copy.

## What it does NOT do

This is a move generator and a correctness harness — nothing more. On purpose:

- It is **not a chess engine**. There is no search, no evaluation, no move
  ordering, no "best move" — only exhaustive legal-move enumeration and
  counting.
- **No UCI / xboard protocol**, no GUI, no game loop, no time management.
- **No opening books, endgame tablebases, or databases** of any kind.
- **No bitboards and no speed tuning for tempo's sake.** Correctness comes
  first; this is plain, readable Python with an 0x88 board and make/unmake.
  It is fast enough to verify the standard depths in minutes, not a
  competitive-speed generator.
- **No external dependencies** — Python standard library only.
- It does **not** track or need the halfmove clock / fullmove number, and does
  not enforce draw rules (50-move, threefold, insufficient material): perft
  counts move sequences, so these are irrelevant to the node totals.

## License

MIT — Copyright (c) 2026 Kai Pfister. See [LICENSE](LICENSE).
