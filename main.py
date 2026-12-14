import os

BITS = [1 << i for i in range(40)]


def clique_cover_search(adj, mask):
    """Maximum independent set size via maximum clique on the complement.

    Tomita-style branch and bound: candidates are a bitmask, a greedy
    colouring of the complement (a clique cover of the original graph)
    gives the bound, vertices branch in decreasing colour order.
    """
    cadj = [mask ^ adj[v] ^ BITS[v] if adj[v] else 0 for v in range(len(adj))]
    best = 0

    def expand(r, p):
        nonlocal best
        if r + p.bit_count() <= best:
            return
        order = []
        uncoloured = p
        colour = 0
        while uncoloured:
            colour += 1
            base = colour << 6
            avail = uncoloured
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                order.append(base | v)
                uncoloured ^= lsb
                avail ^= lsb
                avail &= ~cadj[v]
        for i in range(len(order) - 1, -1, -1):
            code = order[i]
            if r + (code >> 6) <= best:
                return
            v = code & 63
            newp = p & cadj[v]
            if newp:
                expand(r + 1, newp)
            elif r + 1 > best:
                best = r + 1
            p &= ~BITS[v]

    expand(0, mask)
    return best


def branch_reduce_search(adj, mask):
    """Maximum independent set size by branch and reduce on bitmasks.

    Reductions: isolated and leaf vertices are taken. A degree-2 vertex
    v with non-adjacent neighbours a, b branches as: v in the set, or
    both a and b in the set (some optimum has one of these forms).
    Otherwise branch on a maximum-degree vertex. A greedy clique cover
    bounds each node.
    """
    # greedy incumbent, lowest degree first
    m = mask
    best = 0
    while m:
        bv = -1
        bd = 99
        mm = m
        while mm:
            lsb = mm & -mm
            v = lsb.bit_length() - 1
            mm ^= lsb
            d = (adj[v] & m).bit_count()
            if d < bd:
                bd = d
                bv = v
                if d <= 1:
                    break
        best += 1
        m &= ~(BITS[bv] | adj[bv])

    def expand(mask, cur):
        nonlocal best
        while True:
            if cur + mask.bit_count() <= best:
                return
            bv = -1
            bd = -1
            deg2 = -1
            deg2_nb = 0
            acted = False
            mm = mask
            while mm:
                lsb = mm & -mm
                v = lsb.bit_length() - 1
                mm ^= lsb
                if not mask & lsb:
                    continue
                nb = adj[v] & mask
                d = nb.bit_count()
                if d == 0:
                    cur += 1
                    mask ^= lsb
                    acted = True
                elif d == 1:
                    cur += 1
                    mask &= ~(lsb | nb)
                    acted = True
                elif d == 2 and deg2 < 0:
                    deg2 = v
                    deg2_nb = nb
                if d > bd:
                    bd = d
                    bv = v
            if acted:
                if not mask:
                    if cur > best:
                        best = cur
                    return
                continue
            break
        if not mask:
            if cur > best:
                best = cur
            return
        # greedy clique-cover bound
        rest = mask
        bound = 0
        while rest:
            bound += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                rest ^= lsb
                avail &= adj[v] & rest
            if cur + bound > best and bound > mask.bit_count():
                break
        if cur + bound <= best:
            return
        if deg2 >= 0:
            a = (deg2_nb & -deg2_nb).bit_length() - 1
            b = (deg2_nb ^ BITS[a]).bit_length() - 1
            expand(mask & ~(BITS[deg2] | deg2_nb), cur + 1)
            if not adj[a] & BITS[b]:
                expand(mask & ~(BITS[a] | adj[a] | BITS[b] | adj[b]), cur + 2)
            return
        expand(mask & ~(BITS[bv] | adj[bv]), cur + 1)
        expand(mask & ~BITS[bv], cur)

    expand(mask, 0)
    return best


def solve_graph(adj, n):
    mask = 0
    deg_sum = 0
    min_deg = 99
    for v in range(n):
        a = adj[v]
        if a:
            mask |= BITS[v]
            d = a.bit_count()
            deg_sum += d
            if d < min_deg:
                min_deg = d
    if not mask:
        return 0
    active = mask.bit_count()
    # Sparse irregular graphs reduce well; regular and denser graphs
    # are faster under the colouring bound.
    if deg_sum <= 7 * active and min_deg <= 2:
        return active - branch_reduce_search(adj, mask)
    return active - clique_cover_search(adj, mask)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    if name is None:
        name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    answers = []
    if nums:
        pos = 1
        bits = BITS
        for _ in range(nums[0]):
            n = nums[pos]
            m = nums[pos + 1]
            pos += 2
            adj = [0] * 40
            end = pos + 2 * m
            while pos < end:
                u = nums[pos]
                v = nums[pos + 1]
                pos += 2
                adj[u] |= bits[v]
                adj[v] |= bits[u]
            answers.append(str(solve_graph(adj, n)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers))
        if answers:
            fh.write("\n")


main()
