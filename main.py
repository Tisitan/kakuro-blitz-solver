"""Kakuro Blitz batch solver. Bit i of a blank's domain represents digit i+1."""
import os

CLUE_CACHE = {}


def _clue(clue):
    d, a = clue.split(b'\\')
    info = (LOOKUP[int(d or 0)], LOOKUP[int(a or 0)])
    CLUE_CACHE[clue] = info
    return info


def _images(values):
    # A domain maps to the union of the images of its individual digits.
    # Each doubling adds the masks containing the next digit.
    row = [0]
    for v in values:
        row += [m | v for m in row] if v else row
    return row


def _tables():
    bits = [()]
    sums = [0]
    digits = [None] * 512
    for i in range(9):
        bits += [t + (i,) for t in bits]
        sums += [s + i + 1 for s in sums]
        digits[1 << i] = bytes((49 + i,))

    # Group digit subsets by cardinality and sum.
    sets = [[[] for _ in range(46)] for _ in range(10)]
    lookup = [[None] * 10 for _ in range(46)]
    impossible = [0] * 512
    pairs = [impossible] * 46
    triples = [None] * 46
    for mask in range(1, 512):
        sets[len(bits[mask])][sums[mask]].append(mask)
    for n in range(2, 10):
        for s, masks in enumerate(sets[n]):
            if not masks:
                continue
            union = 0
            for m in masks:
                union |= m
            if n == 2:
                partners = [0] * 9
                for m in masks:
                    i, j = bits[m]
                    partners[i] = 1 << j
                    partners[j] = 1 << i
                table = pairs[s] = _images(partners)
            elif n == 3:
                # Fix digit i+1. The other two form a pair, which must
                # exclude both this digit and its possible partner.
                table = triples[s] = []
                for i in range(9):
                    bit = 1 << i
                    rest = s - i - 1
                    img = pairs[rest] if rest >= 3 else impossible
                    table.append((bit, img, 511 ^ (bit | img[bit])))
            else:
                table = s
            lookup[s][n] = union, table, n <= 3
    return lookup, bits, digits, sums, sets, pairs, triples


LOOKUP, BITS, DIGB, SUM, SETS, PAIRS, TRIPLES = _tables()
SINGLE = list(map(bool, DIGB))
COUNT = list(map(len, BITS))


def _search(dom, ctx, changed=None, bits=BITS, single=SINGLE, count=COUNT):
    # A child starts after propagation has stopped. It can reuse both
    # stacks, discarding anything left by a failed sibling.
    targets, runs, short, long, cell_a, cell_d = ctx
    if changed is None:
        pending = [True] * len(targets)
    else:
        pending = [False] * len(targets)
        short.clear()
        long.clear()
        for r in changed:
            pending[r] = True
            targets[r](r)
    # Always drain the cheap pair and triple constraints first.
    while short or long:
        if short:
            r = short.pop()
            pending[r] = False
            cells, others, table = runs[r]
            n = len(cells)
            if n == 2:
                c0, c1 = cells
            else:
                c0, c1, c2 = cells
                d2 = dom[c2]
            d0 = dom[c0]
            d1 = dom[c1]
        else:
            r = long.pop()
            pending[r] = False
            cells, others, table = runs[r]
            # Strip placed digits. When at most three blanks remain, reuse
            # the exact short-run projections with the residual sum.
            fixed = seen = multi = 0
            c0 = c1 = None
            for i in cells:
                d = dom[i]
                if single[d]:
                    if fixed & d:
                        return None
                    fixed |= d
                else:
                    c2, c1, c0 = c1, c0, i
                    multi |= seen & d
                    seen |= d
            n = len(cells) - count[fixed]
            s = table - SUM[fixed]
            if n > 3:
                # With every digit available in at least two positions,
                # neither the initial union nor a forced digit can help.
                if not fixed and multi == 511:
                    continue
                if s < 0:
                    return None
                avail = seen & ~fixed
                allowed = 0
                must = 511
                for m in SETS[n][s]:
                    if m & avail == m:
                        allowed |= m
                        must &= m
                if not allowed:
                    return None
                # A digit in every remaining set with just one possible
                # location must go there. Two such digits there conflict.
                unique = must & ~multi
                if unique or seen != allowed:
                    revisit = False
                    for i in cells:
                        d = dom[i]
                        if not single[d]:
                            x = d & unique
                            if x:
                                if not single[x]:
                                    return None
                            else:
                                x = d & allowed
                                if not x:
                                    return None
                            if x != d:
                                dom[i] = x
                                revisit |= single[x]
                                other = others[i]
                                if not pending[other]:
                                    pending[other] = True
                                    targets[other](other)
                    # A new singleton changes the residual sum. When all
                    # digits had unique positions the run is already done.
                    if revisit and unique != allowed:
                        pending[r] = True
                        long.append(r)
                continue
            if n < 2:
                if not n:
                    if s:
                        return None
                    continue
                if not 1 <= s <= 9:
                    return None
                x = 1 << (s - 1)
                if not dom[c0] & x or fixed & x:
                    return None
                dom[c0] = x
                other = others[c0]
                if not pending[other]:
                    pending[other] = True
                    targets[other](other)
                continue
            d0 = dom[c0] & ~fixed
            d1 = dom[c1] & ~fixed
            if n == 2:
                if not 3 <= s <= 17:
                    return None
                table = PAIRS[s]
            else:
                if not 6 <= s <= 24:
                    return None
                d2 = dom[c2] & ~fixed
                table = TRIPLES[s]

        if n == 2:
            # The partner map is its own inverse on eligible digits.
            nd0 = d0 & table[d1]
            if not nd0:
                return None
            nd1 = table[nd0]
        else:
            # Enumerate just the narrowest domain. Each surviving pair
            # contributes to both of the other domains in one step.
            if count[d0] < count[d2]:
                d0, d2, c0, c2 = d2, d0, c2, c0
            if count[d1] < count[d2]:
                d1, d2, c1, c2 = d2, d1, c2, c1
            nd0 = nd1 = nd2 = 0
            for index in bits[d2]:
                bit, img, clear = table[index]
                x = img[d1] & d0 & clear
                if x:
                    nd0 |= x
                    nd1 |= img[x]
                    nd2 |= bit
            if not nd2:
                return None
            if nd2 != dom[c2]:
                dom[c2] = nd2
                other = others[c2]
                if not pending[other]:
                    pending[other] = True
                    targets[other](other)
        if nd0 != dom[c0]:
            dom[c0] = nd0
            other = others[c0]
            if not pending[other]:
                pending[other] = True
                targets[other](other)
        if nd1 != dom[c1]:
            dom[c1] = nd1
            other = others[c1]
            if not pending[other]:
                pending[other] = True
                targets[other](other)

    # Minimum remaining values. Two is the smallest possible branch.
    best = -1
    best_n = 10
    for i in range(len(dom)):
        d = dom[i]
        if not single[d]:
            n = count[d]
            if n < best_n:
                best = i
                best_n = n
                if n == 2:
                    break
    if best < 0:
        return dom
    crossing = cell_a[best], cell_d[best]
    for index in bits[dom[best]]:
        child = dom.copy()
        child[best] = 1 << index
        result = _search(child, ctx, crossing)
        if result is not None:
            return result
    return None


def solve_block(block):
    tokens = block.split()
    width = block.count(32, 0, block.find(10)) + 1
    size = len(tokens)
    # End the last run and guarantee that the next index() succeeds.
    tokens.extend((None, b'.'))
    index = tokens.index
    dot = b'.'
    across = []
    down = []
    runs = []
    # Each dot passes its down-run ID to the position one row below.
    # Zero works as a sentinel because run zero is always across.
    columns = [0] * (size + width)
    clues = CLUE_CACHE.get
    i = index(dot)
    pos = 0
    while i < size:
        clue = tokens[i - 1]
        a = len(runs)
        row = []
        runs.append((row, down, (clues(clue) or _clue(clue))[1]))
        while tokens[i] == dot:
            d = columns[i]
            if not d:
                clue = tokens[i - width]
                d = len(runs)
                runs.append(([pos], across, (clues(clue) or _clue(clue))[0]))
            else:
                runs[d][0].append(pos)
            columns[i + width] = d
            row.append(pos)
            across.append(a)
            down.append(d)
            pos += 1
            i += 1
        i = index(dot, i + 1)

    masks = []
    targets = []
    short = []
    long = []
    push_short = short.append
    push_long = long.append
    # Once lengths are known, bind each run to its table and work stack.
    # "others" maps a changed blank to its crossing run in constant time.
    for r, (cells, others, lookup) in enumerate(runs):
        mask, table, fast = lookup[len(cells)]
        masks.append(mask)
        runs[r] = cells, others, table
        queue = push_short if fast else push_long
        targets.append(queue)
        queue(r)

    dom = [masks[a] & masks[d] for a, d in zip(across, down)]
    ctx = targets, runs, short, long, across, down
    solved = _search(dom, ctx)
    return block.replace(b'.', b'%b') % tuple(map(DIGB.__getitem__, solved))


def solve_batch(raw):
    return b'\n\n'.join(map(solve_block, raw.split(b'\n\n')))


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(input_dir)
    with open(input_dir + '/' + name, 'rb') as source:
        result = solve_batch(source.read())
    with open(output_dir + '/' + name[:-3] + '.out', 'wb') as output:
        output.write(result)


if __name__ == '__main__':
    main()
    # All files are closed. This one-shot worker can let the OS reclaim
    # its tables without running the interpreter's object teardown.
    os._exit(0)
