#!/usr/bin/env python3
"""Maze shortest path: level-synchronous bidirectional BFS.

Reads one batch of mazes (T, then H W + H grid rows per maze) and prints
one line per maze: fewest steps from S to G, or -1.

Bidirectional BFS expands the smaller frontier one level at a time.
When a newly reached cell was already visited by the other side, the
candidate length is df + 1 + dist_other[cell]. The answer is the
minimum over the whole level; the search stops once
df + db + 1 >= best, since no later level can improve it.
"""

import os
import sys
from array import array

WALL = 35  # ord('#')


def shortest_path(grid, h, w, start, goal):
    """grid: flat bytes of length h * w. start/goal: flat indices."""
    if start == goal:
        return 0
    n = h * w
    dist_f = array('i', [-1]) * n
    dist_b = array('i', [-1]) * n
    front = [start]
    back = [goal]
    dist_f[start] = 0
    dist_b[goal] = 0
    df = 0  # distance of `front` cells from S
    db = 0  # distance of `back` cells from G
    best = -1

    while front and back:
        if len(front) <= len(back):
            dist_self, dist_other = dist_f, dist_b
            frontier, d_self = front, df
            from_front = True
        else:
            dist_self, dist_other = dist_b, dist_f
            frontier, d_self = back, db
            from_front = False
        # Any meeting found at the next level has length >= d_self+1+d_other_min,
        # where d_other_min is the distance of the shallowest other cell;
        # once d_self + d_other_frontier + 1 >= best, this side is done.
        d_other = db if from_front else df
        if best != -1 and d_self + d_other + 1 >= best:
            break
        nxt = []
        add = nxt.append
        nd = d_self + 1
        for idx in frontier:
            r, c = divmod(idx, w)
            if r > 0:
                j = idx - w
                if dist_self[j] < 0 and grid[j] != WALL:
                    dist_self[j] = nd
                    add(j)
                    if dist_other[j] >= 0:
                        cand = nd + dist_other[j]
                        if best < 0 or cand < best:
                            best = cand
            if r + 1 < h:
                j = idx + w
                if dist_self[j] < 0 and grid[j] != WALL:
                    dist_self[j] = nd
                    add(j)
                    if dist_other[j] >= 0:
                        cand = nd + dist_other[j]
                        if best < 0 or cand < best:
                            best = cand
            if c > 0:
                j = idx - 1
                if dist_self[j] < 0 and grid[j] != WALL:
                    dist_self[j] = nd
                    add(j)
                    if dist_other[j] >= 0:
                        cand = nd + dist_other[j]
                        if best < 0 or cand < best:
                            best = cand
            if c + 1 < w:
                j = idx + 1
                if dist_self[j] < 0 and grid[j] != WALL:
                    dist_self[j] = nd
                    add(j)
                    if dist_other[j] >= 0:
                        cand = nd + dist_other[j]
                        if best < 0 or cand < best:
                            best = cand
        if from_front:
            front = nxt
            df = nd
        else:
            back = nxt
            db = nd
    return best


def solve_data(data: bytes):
    """Parse a whole input file and return the list of answers."""
    lines = data.split(b'\n')
    if not lines or not lines[0]:
        return []
    t = int(lines[0])
    pos = 1
    answers = []
    for _ in range(t):
        h, w = map(int, lines[pos].split())
        pos += 1
        rows = lines[pos:pos + h]
        pos += h
        start = goal = -1
        for r, row in enumerate(rows):
            if start < 0:
                p = row.find(b'S')
                if p >= 0:
                    start = r * w + p
            if goal < 0:
                p = row.find(b'G')
                if p >= 0:
                    goal = r * w + p
            if start >= 0 and goal >= 0:
                break
        if start < 0 or goal < 0:
            answers.append(-1)
            continue
        # Only the grid rows up to max(S,G) row may be needed for locating,
        # but BFS needs the full grid; join all rows (rows were sliced
        # fully above, the early break only stopped the find loop).
        grid = b''.join(rows)
        answers.append(shortest_path(grid, h, w, start, goal))
    return answers


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if in_dir and out_dir:
        try:
            names = sorted(n for n in os.listdir(in_dir) if n.endswith('.in'))
        except OSError:
            names = []
        if names:
            for name in names:
                with open(os.path.join(in_dir, name), 'rb') as f:
                    data = f.read()
                out_name = name[:-3] + '.out'
                with open(os.path.join(out_dir, out_name), 'w') as f:
                    f.write('\n'.join(map(str, solve_data(data))) + '\n')
            return
    data = sys.stdin.buffer.read()
    sys.stdout.write('\n'.join(map(str, solve_data(data))) + '\n')


if __name__ == '__main__':
    main()
