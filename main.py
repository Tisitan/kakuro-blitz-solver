"""Exact pure-Python 3.13 Kakuro solver for batch input files."""
import os

CLUE_CACHE = {}


def build_combination_table():
    """Precompute valid digit-set masks, unions, presence masks and full intersection per (length, sum)."""
    table = {}
    digit_sums = [0] * 512
    for mask in range(1, 512):
        bit = mask & -mask
        digit_sums[mask] = digit_sums[mask ^ bit] + bit.bit_length()
        length = mask.bit_count()
        if 2 <= length <= 9:
            key = (length, digit_sums[mask])
            bucket = table.get(key)
            if bucket is None:
                table[key] = [mask]
            else:
                bucket.append(mask)
    for key, values in table.items():
        combos = tuple(values)
        union = 0
        must_all = 511
        presence = [0] * 257
        bit = 1
        for combo in combos:
            union |= combo
            must_all &= combo
            x = combo
            while x:
                low = x & -x
                x ^= low
                presence[low] |= bit
            bit <<= 1
        table[key] = [combos, union, presence, must_all, (1 << len(combos)) - 1, None, None]
    return table


def build_reverse_table():
    reverse = [0] * 512
    for mask in range(1, 512):
        low = mask & -mask
        reverse[mask] = reverse[mask ^ low] | (256 // low)
    return reverse


COMBINATION_TABLE = build_combination_table()
REV9 = build_reverse_table()
PAIR_CLEAR = [511] * 46
for _sum in range(4, 46, 2):
    PAIR_CLEAR[_sum] = 511 ^ (1 << (_sum // 2 - 1))

PAIR_IMAGE = [None] * 46
for _sum in range(3, 18):
    _shift = _sum - 10
    _clear = PAIR_CLEAR[_sum]
    if _shift >= 0:
        PAIR_IMAGE[_sum] = tuple(((REV9[m] << _shift) & 511) & _clear for m in range(512))
    else:
        _right = -_shift
        PAIR_IMAGE[_sum] = tuple((REV9[m] >> _right) & _clear for m in range(512))


L3_CACHE = {}
BITS = [tuple(1 << i for i in range(9) if m >> i & 1) for m in range(512)]
ZERO_IMAGE = (0,) * 512
L3_IMG = [None] * 46
for _sum in range(6, 25):
    _arr = [ZERO_IMAGE] * 512
    _clr = [0] * 512
    for _d in range(1, 10):
        _bit = 1 << (_d - 1)
        _t = _sum - _d
        _pm = 0
        _c = _sum - 2 * _d
        if 1 <= _c <= 9:
            _pm = 1 << (_c - 1)
        _clr[_bit] = ~(_bit | _pm)
        if 3 <= _t <= 17:
            _arr[_bit] = PAIR_IMAGE[_t]
    L3_IMG[_sum] = (_arr, _clr)


def solve_block(block):
    """Parse one puzzle block, solve it, and return solved block bytes."""
    rows = [line.split(b' ') for line in block.split(b'\n')]
    R = len(rows)
    C = len(rows[0])
    cell_runs = []
    run_cells = []
    run_sums = []
    run_other = []
    down_rid = [-1] * C
    cr_append = cell_runs.append
    rc_append = run_cells.append
    rs_append = run_sums.append
    ro_append = run_other.append
    clue_cache = CLUE_CACHE
    ci = 0
    for r in range(1, R):
        row = rows[r]
        above = rows[r - 1]
        ac_rid = -1
        for c in range(1, C):
            if row[c] != b'.':
                continue
            if row[c - 1] == b'.':
                ra = ac_rid
                run_cells[ra].append(ci)
            else:
                clue = row[c - 1]
                info = clue_cache.get(clue)
                if info is None:
                    slash = clue.find(b'\\')
                    down_s = int(clue[:slash]) if slash else 0
                    across_s = int(clue[slash + 1:]) if slash + 1 < len(clue) else 0
                    info = (down_s, across_s)
                    clue_cache[clue] = info
                ra = len(run_cells)
                rc_append([ci])
                rs_append(info[1])
                ro_append([])
                ac_rid = ra
            if above[c] == b'.':
                rd = down_rid[c]
                run_cells[rd].append(ci)
            else:
                clue = above[c]
                info = clue_cache.get(clue)
                if info is None:
                    slash = clue.find(b'\\')
                    down_s = int(clue[:slash]) if slash else 0
                    across_s = int(clue[slash + 1:]) if slash + 1 < len(clue) else 0
                    info = (down_s, across_s)
                    clue_cache[clue] = info
                rd = len(run_cells)
                rc_append([ci])
                rs_append(info[0])
                ro_append([])
                down_rid[c] = rd
            cr_append(ra)
            cr_append(rd)
            run_other[ra].append(rd)
            run_other[rd].append(ra)
            ci += 1

    N = ci
    if N == 0:
        return block
    M = len(run_cells)
    run_combos = [None] * M
    run_unions = [0] * M
    run_punion = [None] * M
    run_pimg = [None] * M
    run_um = [None] * M
    c_must = [0] * M
    cand = [0] * M
    cheap_flag = [0] * M
    buckets = [[] for _ in range(10)]
    for rid in range(M):
        length = len(run_cells[rid])
        total = run_sums[rid]
        entry = COMBINATION_TABLE[length, total]
        combos, union, presence, must_all, all_cand, pu, umc = entry
        if length == 3:
            run_combos[rid] = L3_IMG[total]
        else:
            run_combos[rid] = combos
        run_unions[rid] = union
        c_must[rid] = must_all
        cand[rid] = all_cand
        if length == 2:
            run_pimg[rid] = PAIR_IMAGE[total]
        elif length >= 4 and len(combos) > 1:
            if pu is None:
                lo = [0] * 16
                hi = [0] * 32
                for m in range(1, 16):
                    low = m & -m
                    lo[m] = lo[m ^ low] | presence[low]
                for m in range(1, 32):
                    low = m & -m
                    hi[m] = hi[m ^ low] | presence[low << 4]
                pu = [lo[m & 15] | hi[m >> 4] for m in range(512)]
                entry[5] = pu
            if umc is None:
                umc = {}
                entry[6] = umc
            run_punion[rid] = pu
            run_um[rid] = umc
        cheap_flag[rid] = 1 if (length <= 3 or len(combos) == 1) else 0
        buckets[length].append(rid)

    dom = [run_unions[cell_runs[ci << 1]] & run_unions[cell_runs[(ci << 1) | 1]]
           for ci in range(N)]

    def propagate(dom, cand, c_must, queue):
        in_queue = [False] * M
        cheap = []
        gen = []
        cf = cheap_flag
        for rid in queue:
            in_queue[rid] = True
            if cf[rid]:
                cheap.append(rid)
            else:
                gen.append(rid)
        cheap_head = 0
        gen_head = 0
        while True:
            if cheap_head < len(cheap):
                rid = cheap[cheap_head]
                cheap_head += 1
            elif gen_head < len(gen):
                rid = gen[gen_head]
                gen_head += 1
            else:
                break
            in_queue[rid] = False
            cells = run_cells[rid]
            length = len(cells)
            others = run_other[rid]

            if length == 2:
                c0 = cells[0]
                c1 = cells[1]
                d0 = dom[c0]
                d1 = dom[c1]
                img = run_pimg[rid]
                nd0 = d0 & img[d1]
                nd1 = d1 & img[d0]
                if not nd0 or not nd1:
                    return False
                if nd0 != d0:
                    dom[c0] = nd0
                    other = others[0]
                    if not in_queue[other]:
                        in_queue[other] = True
                        if cf[other]:
                            cheap.append(other)
                        else:
                            gen.append(other)
                if nd1 != d1:
                    dom[c1] = nd1
                    other = others[1]
                    if not in_queue[other]:
                        in_queue[other] = True
                        if cf[other]:
                            cheap.append(other)
                        else:
                            gen.append(other)
                continue

            if length == 3:
                c0 = cells[0]
                c1 = cells[1]
                c2 = cells[2]
                d0 = dom[c0]
                d1 = dom[c1]
                d2 = dom[c2]
                key = run_sums[rid] << 27 | d0 << 18 | d1 << 9 | d2
                cached = L3_CACHE.get(key)
                if cached is None:
                    imgs, clears = run_combos[rid]
                    nd0 = 0
                    for low in BITS[d0]:
                        if imgs[low][d1] & d2 & clears[low]:
                            nd0 |= low
                    nd1 = 0
                    for low in BITS[d1]:
                        if imgs[low][d0] & d2 & clears[low]:
                            nd1 |= low
                    nd2 = 0
                    for low in BITS[d2]:
                        if imgs[low][d0] & d1 & clears[low]:
                            nd2 |= low
                    cached = (nd0, nd1, nd2)
                    L3_CACHE[key] = cached
                else:
                    nd0, nd1, nd2 = cached
                if not nd0:
                    return False
                if not nd1:
                    return False
                if not nd2:
                    return False
                if nd0 != d0:
                    dom[c0] = nd0
                    other = others[0]
                    if not in_queue[other]:
                        in_queue[other] = True
                        if cf[other]:
                            cheap.append(other)
                        else:
                            gen.append(other)
                if nd1 != d1:
                    dom[c1] = nd1
                    other = others[1]
                    if not in_queue[other]:
                        in_queue[other] = True
                        if cf[other]:
                            cheap.append(other)
                        else:
                            gen.append(other)
                if nd2 != d2:
                    dom[c2] = nd2
                    other = others[2]
                    if not in_queue[other]:
                        in_queue[other] = True
                        if cf[other]:
                            cheap.append(other)
                        else:
                            gen.append(other)
                continue

            combos = run_combos[rid]
            if len(combos) == 1:
                fixed = combos[0]
                while True:
                    singles = 0
                    non_single = 0
                    seen = 0
                    multi = 0
                    for ci in cells:
                        dj = dom[ci]
                        if not dj:
                            return False
                        if dj & (dj - 1):
                            non_single += 1
                            multi |= seen & dj
                            seen |= dj
                        else:
                            if singles & dj:
                                return False
                            singles |= dj
                    if (seen | singles) != fixed:
                        return False
                    if singles & seen:
                        for j in range(length):
                            ci = cells[j]
                            dj = dom[ci]
                            if dj & (dj - 1):
                                nd = dj & ~singles
                                if not nd:
                                    return False
                                dom[ci] = nd
                                other = others[j]
                                if not in_queue[other]:
                                    in_queue[other] = True
                                    if cf[other]:
                                        cheap.append(other)
                                    else:
                                        gen.append(other)
                        continue
                    if non_single <= 1:
                        break
                    unique = seen & ~multi
                    if not unique:
                        break
                    assigned = False
                    for j in range(length):
                        ci = cells[j]
                        dj = dom[ci]
                        if dj & (dj - 1):
                            u = dj & unique
                            if u:
                                if u & (u - 1):
                                    return False
                                dom[ci] = u
                                assigned = True
                                other = others[j]
                                if not in_queue[other]:
                                    in_queue[other] = True
                                    if cf[other]:
                                        cheap.append(other)
                                    else:
                                        gen.append(other)
                    if not assigned:
                        break
                continue

            old_cand = cand[rid]
            punion = run_punion[rid]
            valid = old_cand
            both = 0
            for ci in cells:
                d = dom[ci]
                both |= d
                valid &= punion[d]
                if not valid:
                    break
            if valid:
                missing = run_unions[rid] & ~both
                if missing:
                    valid &= ~punion[missing]
            if not valid:
                return False
            self_changed = False
            if valid != old_cand:
                cand[rid] = valid
                umc = run_um[rid]
                um = umc.get(valid)
                if um is None:
                    union = 0
                    must = 511
                    x = valid
                    while x:
                        low = x & -x
                        combo = combos[low.bit_length() - 1]
                        union |= combo
                        must &= combo
                        x ^= low
                    um = (union, must)
                    umc[valid] = um
                else:
                    union, must = um
                c_must[rid] = must
                for j in range(length):
                    ci = cells[j]
                    nd = dom[ci] & union
                    if not nd:
                        return False
                    if nd != dom[ci]:
                        dom[ci] = nd
                        other = others[j]
                        if not in_queue[other]:
                            in_queue[other] = True
                            if cf[other]:
                                cheap.append(other)
                            else:
                                gen.append(other)
            else:
                must = c_must[rid]

            singles = 0
            other_union = 0
            if must:
                seen = 0
                multi = 0
                for ci in cells:
                    d = dom[ci] & must
                    multi |= seen & d
                    seen |= d
                if seen != must:
                    return False
                unique = seen & ~multi
            else:
                unique = 0
            if unique:
                for j in range(length):
                    ci = cells[j]
                    dc = dom[ci]
                    u = dc & unique
                    if u:
                        if u & (u - 1):
                            return False
                        if u != dc:
                            dom[ci] = u
                            self_changed = True
                            other = others[j]
                            if not in_queue[other]:
                                in_queue[other] = True
                                if cf[other]:
                                    cheap.append(other)
                                else:
                                    gen.append(other)
                        dc = u
                    if dc & (dc - 1):
                        other_union |= dc
                    else:
                        if singles & dc:
                            return False
                        singles |= dc
            else:
                for ci in cells:
                    dc = dom[ci]
                    if dc & (dc - 1):
                        other_union |= dc
                    else:
                        if singles & dc:
                            return False
                        singles |= dc
            if singles & other_union:
                for j in range(length):
                    ci = cells[j]
                    dc = dom[ci]
                    if dc & (dc - 1):
                        nd = dc & ~singles
                        if not nd:
                            return False
                        if nd != dc:
                            dom[ci] = nd
                            self_changed = True
                            other = others[j]
                            if not in_queue[other]:
                                in_queue[other] = True
                                if cf[other]:
                                    cheap.append(other)
                                else:
                                    gen.append(other)

            if self_changed and not in_queue[rid]:
                in_queue[rid] = True
                if cf[rid]:
                    cheap.append(rid)
                else:
                    gen.append(rid)
        return True

    initial_queue = []
    for _l in range(2, 10):
        initial_queue.extend(buckets[_l])
    if not propagate(dom, cand, c_must, initial_queue):
        return block

    def dfs(dom, cand, c_must):
        best = -1
        best_n = 10
        for i in range(N):
            d = dom[i]
            n = d.bit_count()
            if 1 < n < best_n:
                best = i
                best_n = n
                if n == 2:
                    break
        if best < 0:
            return dom
        d = dom[best]
        r0 = cell_runs[best << 1]
        r1 = cell_runs[(best << 1) | 1]
        while d:
            bit = d & -d
            d ^= bit
            ndom = dom[:]
            ncand = cand[:]
            nm = c_must[:]
            ndom[best] = bit
            if propagate(ndom, ncand, nm, [r0, r1]):
                result = dfs(ndom, ncand, nm)
                if result is not None:
                    return result
        return None

    solved_dom = dfs(dom, cand, c_must)
    if solved_dom is None:
        return block
    out = bytearray(block)
    pos = block.find(b'.')
    i = 0
    while pos >= 0:
        out[pos] = 48 + solved_dom[i].bit_length()
        i += 1
        pos = block.find(b'.', pos + 1)
    return bytes(out)


def solve_batch(raw):
    out_blocks = []
    for block in raw.split(b'\n\n'):
        block = block.rstrip(b'\n')
        if not block:
            continue
        out_blocks.append(solve_block(block))
    return b'\n\n'.join(out_blocks) + b'\n'


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = None
    for entry in os.listdir(input_dir):
        if entry.endswith('.in'):
            name = entry
            break
    raw = open(input_dir + '/' + name, 'rb').read()
    result = solve_batch(raw)
    open(output_dir + '/' + name[:-3] + '.out', 'wb').write(result)


if __name__ == '__main__':
    main()
