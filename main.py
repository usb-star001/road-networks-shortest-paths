import sys
import os

try:
    from _heapq import heappush, heappop
except ImportError:
    from heapq import heappush, heappop

INF = 1 << 62
TABLE = bytes.maketrans(b" \n\r\t", b",,,,")


class _ScanCtx:
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    memo = {}


def parse_ints(data):
    try:
        from _json import make_scanner
        scan = make_scanner(_ScanCtx())
        text = data.translate(TABLE).strip(b",")
        obj, _ = scan("[" + text.decode() + "]", 0)
        return obj
    except Exception:
        return list(map(int, data.split()))


def heap_core(adj, hubs, N):
    dist = [INF] * N
    heap = []
    push = heappush
    pop = heappop
    for h in hubs:
        if dist[h] != 0:
            dist[h] = 0
            push(heap, h)
    count = 0
    total = 0
    while heap:
        x = pop(heap)
        d = x >> 13
        u = x & 8191
        if d != dist[u]:
            continue
        count += 1
        total += d
        if count == N:
            break
        for e in adj[u]:
            v = e >> 20
            nd = d + (e & 1048575)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 13) | v)
    return count, total


def dial_core(adj, hubs, N, C):
    B = 1
    while B <= C:
        B <<= 1
    Bm = B - 1
    buckets = [[] for _ in range(B)]
    dist = [INF] * N
    settled = bytearray(N)
    mask = 0
    queued = 0
    for h in hubs:
        if dist[h] != 0:
            dist[h] = 0
            buckets[0].append(h)
            queued += 1
    mask |= 1
    count = 0
    total = 0
    cur = 0
    full = (1 << B) - 1
    while queued:
        idx = cur & Bm
        b = buckets[idx]
        while b:
            u = b.pop()
            queued -= 1
            if settled[u] or dist[u] != cur:
                continue
            settled[u] = 1
            count += 1
            total += cur
            for e in adj[u]:
                v = e >> 20
                nd = cur + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    bi = nd & Bm
                    buckets[bi].append(v)
                    mask |= 1 << bi
                    queued += 1
        mask &= ~(1 << idx)
        if count == N or not queued:
            break
        cur += 1
        idx = cur & Bm
        rot = ((mask >> idx) | (mask << (B - idx))) & full
        cur += (rot & -rot).bit_length() - 1
    return count, total


def zero_core(adj, hubs, N):
    seen = bytearray(N)
    stack = list(hubs)
    count = 0
    while stack:
        u = stack.pop()
        if seen[u]:
            continue
        seen[u] = 1
        count += 1
        for e in adj[u]:
            v = e >> 20
            if not seen[v]:
                stack.append(v)
    return count, 0


def solve(data):
    a = parse_ints(data)
    if not a:
        return ""
    out = []
    p = 1
    for _ in range(a[0]):
        N = a[p]
        M = a[p + 1]
        S = a[p + 2]
        p += 3
        hubs = a[p:p + S]
        p += S
        q = p
        p += 3 * M
        if M == 0:
            out.append(str(S) + " 0")
            continue
        if S == N:
            out.append(str(N) + " 0")
            continue
        us = a[q:q + 3 * M:3]
        vs = a[q + 1:q + 3 * M + 1:3]
        ws = a[q + 2:q + 3 * M + 2:3]
        if M > 2 * N * N:
            mat = [[INF] * N for _ in range(N)]
            for u, v, w in zip(us, vs, ws):
                row = mat[u]
                if w < row[v]:
                    row[v] = w
            adj = [[(v << 20) | w for v, w in enumerate(row) if w != INF] for row in mat]
        else:
            adj = [[] for _ in range(N)]
            for u, v, w in zip(us, vs, ws):
                adj[u].append((v << 20) | w)
        C = max(ws)
        if C == 0:
            count, total = zero_core(adj, hubs, N)
        elif C <= 31 or (C <= 127 and M >= 5 * N):
            count, total = dial_core(adj, hubs, N, C)
        else:
            count, total = heap_core(adj, hubs, N)
        out.append(str(count) + " " + str(total))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for fn in os.listdir(in_dir):
            if fn.endswith(".in"):
                name = fn
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        sys.stdout.write(solve(data))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        pass
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
