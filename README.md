# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/YunobiAirdrop/makefun-vertex-cover/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/YunobiAirdrop/makefun-vertex-cover/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 undirected graphs
of up to 40 vertices, in pure Python 3.13 (standard library only).

`main.py` reads the batch file from the input directory
(`MAKEFUN_INPUT_DIR`, falling back to `/input`) and writes one integer per
graph to the matching `.out` file in the output directory
(`MAKEFUN_OUTPUT_DIR`, falling back to `/output`).

## Method

The cover size is `active vertices - maximum independent set size`.
Adjacency is stored as Python integer bitmasks and the batch is parsed in
bulk. Two exact searches share the work:

- Regular and denser graphs: maximum clique on the complement graph with
  a Tomita-style greedy colouring bound (a clique cover of the original
  graph), branching in decreasing colour order over bitmask candidates.
- Sparse irregular graphs: branch and reduce — isolated and leaf vertices
  are taken, a degree-2 vertex branches as itself versus both of its
  neighbours, otherwise branching on a maximum-degree vertex, bounded by
  a greedy clique cover.

Duplicate edges are absorbed by the bitmask representation.
