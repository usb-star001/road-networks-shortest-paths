# road-networks-shortest-paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/usb-star001/road-networks-shortest-paths/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/usb-star001/road-networks-shortest-paths/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest multi-source Dijkstra for 32 weighted road networks in Python: C-scanner parsing, packed-heap Dijkstra, matrix dedupe for dense maps and bucket Dijkstra for small road lengths.

`main.py` reads T weighted directed networks from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`) and writes one line per map to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR`): the count of nodes reachable from the nearest start hub and the sum of their shortest distances.

How it runs fast:

- Every integer is parsed at once with the C JSON scanner (`_json.make_scanner`) over the input bytes with whitespace translated to commas, with a `map(int, split)` fallback. No `json` or `heapq` Python-module compile cost: the heap is `_heapq`'s C `heappush`/`heappop`.
- Roads are packed into single integers (`target << 20 | weight`) in per-node adjacency lists built from strided slices of the parsed integers.
- The general solver is a multi-source Dijkstra with packed heap entries (`distance << 13 | node`), stale-entry skipping, and count/sum accumulated when a node settles.
- Dense maps (more than `2 * N * N` roads) first collapse parallel roads through a min-matrix, then run the same heap Dijkstra on the deduped adjacency.
- Small road lengths (max weight at most 31, or at most 127 on denser maps) use a circular bucket (Dial) Dijkstra with a power-of-two bucket ring and a nonempty-bucket bitmask.
- All-zero road lengths use a plain reachability walk; maps with no roads or with every node a hub answer directly.

Verified before submission:

- The brief's sample (`5 11`) and all 3 kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) match the reference outputs byte for byte, in two consecutive runs with identical bytes.
- 409 randomized cases (1–32 maps; N up to 700; zero weights, parallel roads, self-loops, disconnected parts, weights up to 1,000,000) match an independent reference Dijkstra with 0 failures.
- Local timing (Python 3.12.3 on the build machine, median `solve()` times): ex1-brief 0.02 ms, ex2-edges 4.1 ms, p1-practice 43.1 ms (47.3 ms total over the 3 dev examples); a largest-size map (5,000 nodes, 25,000 roads) solves in about 25 ms and a 32-map mixed test in about 62 ms. The live dev bar at build time was rank 3 at 80,700 µs CPU (rank 1 at 72,800 µs).

## Run it

```sh
python3 -P -s main.py
```

With no `/input` directory present, the program reads the input from standard input and writes the answer to standard output, so the brief's sample check also works:

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
