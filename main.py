"""Max-Flow Blitz solver (v2, speed revision): Dinic's algorithm.

Reads networks back to back from the single test file in
$MAKEFUN_INPUT_DIR (else /input) and writes one integer max-flow
answer per network to $MAKEFUN_OUTPUT_DIR (else /output).
Falls back to stdin -> stdout when no input directory/files exist.

Exactness is unchanged from v1: integer capacities throughout, a full
Dinic blocking-flow computation, no approximation anywhere.

Speed changes over v1 (each kept only because it measured faster on a
local suite recreating the hidden-test families; see notes below):
- The residual graph is built in the same pass that walks the parsed
  numbers, instead of materialising an edge list and then a merged
  dict and then the graph (three passes in v1). Zero-capacity edges
  and self-loops are skipped as before.
- Parallel edges: whether merging them first pays depends on how many
  there are. A network with many repeated (u, v) pairs (the repeated-
  edges family repeats most of its pairs) solves faster on the merged
  graph; a network with almost none solves faster built directly,
  because the merge dict costs more than the few duplicate edges it
  removes. So each network is sampled first (up to 128 evenly spaced
  edges): if at least a tenth of the sampled non-loop edges repeat an
  earlier sampled pair, the graph is built merged (capacities summed
  into the first edge for the pair, exactly as v1 did); otherwise it
  is built directly, where parallel edges simply coexist as separate
  residual pairs, which Dinic handles exactly.
- The Dinic inner loops cache adjacency lengths (alen) and the BFS
  queue length instead of calling len() in the hot loops, and the
  level / current-arc arrays are rebuilt with C-speed list
  multiplication ([-1] * n, [0] * n) instead of Python-level loops.
  Residual edges stay in paired parallel arrays: edge i and edge
  i ^ 1 are reverses of each other. The iterative DFS, its dead-node
  pruning (level[v] = -1 when a node exhausts its level edges), and
  the path bottleneck/backtrack logic are v1's, unchanged.

Python 3.13, standard library only.
"""

import os
import sys


def solve_data(data):
    """Parse all networks in `data` (bytes) and return the answers."""
    nums = list(map(int, data.split()))
    answers = []
    idx = 0
    total = len(nums)
    append_ans = answers.append
    while idx + 1 < total:
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        base = idx
        idx += 3 * m
        if n < 2 or m == 0:
            append_ans("0")
            continue
        s = 0
        t = n - 1
        to = []
        cap = []
        adj = [[] for _ in range(n)]
        # --- Build the residual graph (see module docstring) --------
        merged_build = False
        if m >= 64:
            step = m / 128.0
            seen = set()
            dups = 0
            cnt = 0
            for j in range(128):
                p = base + 3 * int(j * step)
                u = nums[p]
                v = nums[p + 1]
                if u != v:
                    k = u * n + v
                    if k in seen:
                        dups += 1
                    else:
                        seen.add(k)
                    cnt += 1
            if cnt and dups * 10 >= cnt:
                merged_build = True
        if merged_build:
            pos = {}
            get = pos.get
            for j in range(m):
                p = base + 3 * j
                u = nums[p]
                v = nums[p + 1]
                c = nums[p + 2]
                if u != v and c > 0:
                    k = u * n + v
                    e = get(k)
                    if e is None:
                        pos[k] = len(to)
                        adj[u].append(len(to))
                        to.append(v)
                        cap.append(c)
                        adj[v].append(len(to))
                        to.append(u)
                        cap.append(0)
                    else:
                        cap[e] += c
        else:
            for j in range(m):
                p = base + 3 * j
                u = nums[p]
                v = nums[p + 1]
                c = nums[p + 2]
                if u != v and c > 0:
                    adj[u].append(len(to))
                    to.append(v)
                    cap.append(c)
                    adj[v].append(len(to))
                    to.append(u)
                    cap.append(0)
        alen = [len(a) for a in adj]

        # --- Dinic ---------------------------------------------------
        flow = 0
        while True:
            # BFS: build the level graph.
            level = [-1] * n
            level[s] = 0
            queue = [s]
            head = 0
            qlen = 1
            while head < qlen:
                v = queue[head]
                head += 1
                nxt = level[v] + 1
                for e in adj[v]:
                    if cap[e]:
                        w = to[e]
                        if level[w] < 0:
                            level[w] = nxt
                            queue.append(w)
                            qlen += 1
            if level[t] < 0:
                break

            # Iterative DFS: blocking flow in the level graph.
            it = [0] * n
            nodes = [s]   # current path, as nodes
            path = []     # current path, as edge ids
            while nodes:
                v = nodes[-1]
                if v == t:
                    # Bottleneck of the current path.
                    b = None
                    sat = 0
                    for i, e in enumerate(path):
                        ce = cap[e]
                        if b is None or ce < b:
                            b = ce
                            sat = i
                    for e in path:
                        cap[e] -= b
                        cap[e ^ 1] += b
                    flow += b
                    # Backtrack to just before the first saturated edge.
                    del path[sat:]
                    del nodes[sat + 1:]
                    continue
                # Advance from v along a level edge with residual cap.
                av = adj[v]
                i = it[v]
                lv = level[v] + 1
                al = alen[v]
                advanced = False
                while i < al:
                    e = av[i]
                    if cap[e] and level[to[e]] == lv:
                        it[v] = i
                        path.append(e)
                        nodes.append(to[e])
                        advanced = True
                        break
                    i += 1
                if advanced:
                    continue
                it[v] = i
                level[v] = -1  # v is dead in this phase; prune it
                nodes.pop()
                if path:
                    path.pop()
        append_ans(str(flow))
    return answers


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    files = []
    if os.path.isdir(in_dir):
        files = sorted(
            f for f in os.listdir(in_dir)
            if os.path.isfile(os.path.join(in_dir, f))
        )
    if files:
        os.makedirs(out_dir, exist_ok=True)
        for name in files:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            text = "\n".join(solve_data(data))
            if text:
                text += "\n"
            # Primary name per the kit: <id>.in -> <id>.out.
            if name.endswith(".in"):
                out_name = name[:-3] + ".out"
            else:
                out_name = name + ".out"
            with open(os.path.join(out_dir, out_name), "w") as fh:
                fh.write(text)
    else:
        data = sys.stdin.buffer.read()
        text = "\n".join(solve_data(data))
        if text:
            sys.stdout.write(text + "\n")


if __name__ == "__main__":
    main()
