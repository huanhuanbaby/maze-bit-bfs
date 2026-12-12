"""64-Maze Blitz solver: exact shortest path in grid mazes via bit-parallel BFS.

Each maze is packed into one Python int (one bit per cell, '#' = 0, else 1).
A BFS layer is expanded with four shifts and two column masks, so a whole
frontier moves in a handful of big-int ops instead of per-cell Python work.
Reads a batch from stdin (T, then per maze 'R C' + R rows) and prints one
answer per maze: minimum 4-directional steps S->E, or -1. If /input holds
*.in files (harness file mode), each is solved to /output/<id>.out instead.
"""

import os
import sys

# translate table: '#' -> '0', every other byte -> '1'
_TAB = bytes(48 if i == 35 else 49 for i in range(256))


def solve_batch(data: bytes) -> bytes:
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(t):
        if idx + 1 >= len(toks):
            break
        rows_n = int(toks[idx])
        cols = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + rows_n]
        idx += rows_n
        grid = b"".join(rows)
        n = rows_n * cols
        if len(grid) < n:  # rows may contain spaces in some encodings
            grid = grid.replace(b" ", b"")[:n]
        s_pos = grid.find(b"S")
        e_pos = grid.find(b"E")
        if s_pos < 0 or e_pos < 0:
            append("-1")
            continue
        open_mask = int(grid.translate(_TAB), 2)
        start = 1 << (n - 1 - s_pos)
        goal = 1 << (n - 1 - e_pos)
        # column masks in bit space (bit n-1-p for cell p = r*cols + c)
        col_first = 0
        col_last = 0
        for r in range(rows_n):
            base = n - 1 - r * cols
            col_first |= 1 << base
            col_last |= 1 << (base - cols + 1)
        not_first = ~col_first
        not_last = ~col_last
        visited = start
        frontier = start
        steps = 0
        ans = -1
        while frontier:
            if frontier & goal:
                ans = steps
                break
            nxt = (
                ((frontier >> 1) & not_first)
                | ((frontier << 1) & not_last)
                | (frontier >> cols)
                | (frontier << cols)
            ) & open_mask & ~visited
            visited |= nxt
            frontier = nxt
            steps += 1
        append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main() -> None:
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open(os.path.join(in_dir, name), "rb") as f:
                    data = f.read()
                with open(os.path.join("/output", name[:-3] + ".out"), "wb") as f:
                    f.write(solve_batch(data))
            return
    sys.stdout.buffer.write(solve_batch(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
