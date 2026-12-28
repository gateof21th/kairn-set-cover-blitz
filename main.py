import os
import sys
sys.setrecursionlimit(10000)


def solve_one(u, raw_masks):
    full = (1 << u) - 1
    masks = []
    seen = set()
    union = 0
    for m in raw_masks:
        union |= m
        if m and m not in seen:
            seen.add(m)
            masks.append(m)
    if union != full:
        return -1
    # Relabel elements rarest-first: the lowest set bit of the uncovered
    # mask is then a minimum-degree element, the best branching choice.
    degree = [0] * u
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            degree[lsb.bit_length() - 1] += 1
            mm ^= lsb
    order = sorted(range(u), key=degree.__getitem__)
    pos = [0] * u
    for i, e in enumerate(order):
        pos[e] = i
    relabeled = []
    for m in masks:
        nm = 0
        mm = m
        while mm:
            lsb = mm & -mm
            nm |= 1 << pos[lsb.bit_length() - 1]
            mm ^= lsb
        relabeled.append(nm)
    masks = relabeled
    masks.sort(key=int.bit_count, reverse=True)
    if masks[0] == full:
        return 1
    # Drop sets that are subsets of another set: they can never help
    # a minimum cover (swap in the superset instead).
    kept = []
    for m in masks:
        for k in kept:
            if m | k == k:
                break
        else:
            kept.append(m)
    masks = kept
    sizes = [m.bit_count() for m in masks]
    max_size = sizes[0]
    # prefix[r] = most elements r sets could possibly cover.
    prefix = [0]
    for s in sizes:
        prefix.append(prefix[-1] + s)

    # Greedy cover: an upper bound.
    uncovered = full
    upper = 0
    while uncovered:
        best_gain = -1
        best_mask = 0
        for m in masks:
            g = (m & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best_mask = m
        uncovered &= ~best_mask
        upper += 1

    lower = -(-u // max_size)
    if lower >= upper:
        return upper

    # Sets containing each element, largest first (masks already sorted),
    # plus each element's conflict mask (union of its sets).
    by_elem = [[] for _ in range(u)]
    by_idx = [[] for _ in range(u)]
    conflict = [0] * u
    for i, m in enumerate(masks):
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            by_elem[e].append(m)
            by_idx[e].append(i)
            conflict[e] |= m
            mm ^= lsb
    by_elem = [tuple(x) for x in by_elem]

    # Packing lower bound: elements no two of which share a set each
    # need their own set. Rarest-first order makes this greedy packing
    # reasonably large.
    rem = full
    pack = 0
    while rem:
        pack += 1
        lsb = rem & -rem
        rem &= ~conflict[lsb.bit_length() - 1]
    if pack > lower:
        lower = pack
        if lower >= upper:
            return upper

    # Dual-feasible element weights: every set's weights sum to at most
    # 1, so the weights of the uncovered elements lower-bound how many
    # more sets are needed. Start uniform (1 / largest set) and raise
    # each weight, rarest element first, until some set containing it
    # is tight. This is a cheap approximation to the fractional
    # set-cover bound, usually far stronger than size counting alone.
    w = [1.0 / max_size] * u
    set_sum = [s / max_size for s in sizes]
    for e in range(u):
        slack = 1.0
        for i in by_idx[e]:
            s = 1.0 - set_sum[i]
            if s < slack:
                slack = s
        if slack > 1e-12:
            w[e] += slack
            for i in by_idx[e]:
                set_sum[i] += slack
    total_w = sum(w)
    weight_lower = int(total_w + 1.0 - 1e-9)
    if weight_lower > lower:
        lower = weight_lower
        if lower >= upper:
            return upper

    # Byte-chunk tables so a branch's covered weight is five lookups
    # instead of a walk over its bits.
    tables = []
    for c in range(5):
        tab = [0.0] * 256
        for b in range(1, 256):
            lsb = b & -b
            idx = c * 8 + lsb.bit_length() - 1
            tab[b] = tab[b ^ lsb] + (w[idx] if idx < u else 0.0)
        tables.append(tab)
    t0, t1, t2, t3, t4 = tables

    def can_cover(rem, r, weight):
        if not rem:
            return True
        if r == 1:
            for m in by_elem[(rem & -rem).bit_length() - 1]:
                if m & rem == rem:
                    return True
            return False
        if rem.bit_count() > prefix[r]:
            return False
        if weight > r + 1e-9:
            return False
        # Packing bound on the uncovered elements.
        rr = rem
        cnt = 0
        while rr:
            cnt += 1
            if cnt > r:
                return False
            lsb = rr & -rr
            rr &= ~conflict[lsb.bit_length() - 1]
        # Branch on a minimum-degree uncovered element: every cover
        # uses one of the sets containing it.
        e = (rem & -rem).bit_length() - 1
        for m in by_elem[e]:
            gain = m & rem
            gw = (t0[gain & 255] + t1[(gain >> 8) & 255] +
                  t2[(gain >> 16) & 255] + t3[(gain >> 24) & 255] +
                  t4[gain >> 32])
            nw = weight - gw
            if nw > r - 1 + 1e-9:
                continue
            if can_cover(rem & ~m, r - 1, nw):
                return True
        return False

    for k in range(lower, upper):
        if can_cover(full, k, total_w):
            return k
    return upper


def solve(data):
    nums = iter(map(int, data.split()))
    try:
        t = next(nums)
    except StopIteration:
        return b""
    out = []
    for _ in range(t):
        u = next(nums)
        m = next(nums)
        masks = []
        for _ in range(m):
            k = next(nums)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(nums)
            masks.append(mask)
        out.append(str(solve_one(u, masks)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
