"""Finite EFX certificates. Run with Python 3.10+ and the standard library only."""
import argparse
import json
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, context):
    if not ok:
        raise ValueError(f"Check failed for {context}")


def words(length):
    for digits in product("012", repeat=length):
        yield "".join(digits)


def templates():
    """3n+1. Exhaust every partial assignment, including the empty assignment."""
    for h in (3, 4, 5):
        m = 3 * h + 4
        if h == 3:
            columns = [w for w in words(3) if w.count("0") % 2]
        else:
            seed = "1102101022020120012"[:m]
            columns = ["".join(seed[(g + i) % m] for i in range(h))
                       for g in range(m)]
        require(len(columns) == m, (h, "column count"))
        minima, count = [m] * (h + 1), 0
        for pattern in product("-012", repeat=h):
            k = h - pattern.count("-")
            size = sum(any(a == b for a, b in zip(col, pattern)) for col in columns)
            require(size >= 3 * k, (h, pattern, size))
            minima[k] = min(minima[k], size)
            count += 1
        require(count == 4**h, (h, count))
        print(f"3n+1  h={h}  partial={count}  minima(k=1..h)={minima[1:]}")


def partition(bundles, h):
    # Reject duplicate, missing, out-of-range and non-integer indices.
    require(type(bundles) is list and len(bundles) == h + 2, "bundle count")
    require(all(type(b) is list for b in bundles), "bundle format")
    require(sorted(map(len, bundles)) == [2] * h + [3, 3], "bundle sizes")
    flat = [x for b in bundles for x in b]
    require(all(type(x) is int for x in flat), "index type")
    require(sorted(flat) == list(range(2 * h + 6)), "not a partition")


def small8():
    """h=1. Build allowable bundles separately, then enumerate complete partitions."""
    goods = frozenset(range(8))
    tests = [({0, 1, 2},), ({3, 4, 5},), ({0, 1}, {3, 4})]
    types = [(frozenset(E), critical)
             for size in range(3) for E in combinations(range(8), size)
             for critical in ([False, True] if size == 2 else [False])]
    require(len(types) == 65, "eight-good types")

    def label(E, critical, X):
        return "0" if not E & X else ("2" if critical and E <= X else "1")

    allowed, numerical = [], []
    for queries in tests:
        groups = {}
        for E, critical in types:
            key = "".join(label(E, critical, X) for X in queries)
            groups.setdefault(key, []).append((E, critical))
        viable = {}
        for key, group in groups.items():
            viable[key] = set()
            for size in (2, 3):
                for B in combinations(range(8), size):
                    b = frozenset(B)
                    if all(not b & E if size == 2 else not (bad and E <= b)
                           for E, bad in group):
                        viable[key].add(b)
        allowed.append(viable)
        # Numerical control, H=10. Loss pairs (3,7) hit equality, (7,8)
        # are critical. Infer the transcript by summing actual values.
        examples = {}
        for E, bad in types:
            values = [10] * 8
            for g, loss in zip(sorted(E), (7, 8) if bad else (3, 7)):
                values[g] -= loss
            losses = [10 * len(X) - sum(values[g] for g in X) for X in queries]
            code = "".join("0" if d == 0 else "1" if d <= 10 else "2" for d in losses)
            examples.setdefault(code, []).append(values)
        require(examples.keys() == groups.keys(), "numerical transcript keys")
        numerical.append(examples)

    output, comparisons = {}, 0
    for keys in product(*(sorted(a) for a in allowed)):
        key = "".join(keys)
        a, b, c = [a[k] for a, k in zip(allowed, keys)]
        roles = set()
        for A, B in product(sorted(a, key=sorted), sorted(b, key=sorted)):
            if A & B:
                continue
            C = goods - A - B
            if C not in c:
                continue
            bundles = list(map(sorted, (A, B, C)))
            partition(bundles, 1)
            roles.add(list(map(len, bundles)).index(2))
            output.setdefault(key, bundles)
        require(roles, ("no witness", key))
        if key in ("0101", "1010"):
            require(roles == ({"0101": {0}, "1010": {1}}[key]), ("roles", key))
        # EFX inequalities involve only the observing agent's valuations.
        for i, own_key in enumerate(keys):
            for vals in numerical[i][own_key]:
                prices = [sum(vals[g] for g in B) for B in output[key]]
                for j, B in enumerate(output[key]):
                    if i != j:
                        for g in B:
                            require(prices[i] >= prices[j] - vals[g], (key, i, j, g))
                            comparisons += 1
    require(len(output) == 54, "eight-good transcripts")
    print(f"2n+2  h=1  transcripts={len(output)}  types=65  EFX comparisons={comparisons}")
    print("Pair recipient forced by category information at 0101=A and 1010=B")
    return output


def plans():
    seen = set()
    for line in (HERE / "plans.txt").read_text(encoding="utf-8").splitlines():
        size, *rows = line.split()
        h = int(size)
        require(h in range(2, 6) and h not in seen, ("plan", h))
        seen.add(h)
        require(len(rows) == h + 2, ("row count", h))
        for i, row in enumerate(rows):
            require(len(row) == 2 * h + 6, ("row length", h, i))
            require(set(row) == set("012" if i < h else "01"), ("alphabet", h, i))
        yield h, rows
    require(seen == {2, 3, 4, 5}, "plan coverage")


def assign(slots):
    """Match indivisible slots to goods by rerouting earlier tentative choices."""
    owner = [-1] * len(slots)

    def visit(s, used):
        for g in slots[s]:
            if g in used:
                continue
            used.add(g)
            if owner[g] < 0 or visit(owner[g], used):
                owner[g] = s
                return True
        return False

    for s in sorted(range(len(slots)), key=lambda t: len(slots[t])):
        if not visit(s, set()):
            return None
    by_slot = [-1] * len(slots)
    for g, s in enumerate(owner):
        by_slot[s] = g
    return by_slot


def sides(row, cat):
    universe = tuple(range(len(row)))
    for bit in {"0": "1", "1": "01", "2": "0"}[cat]:
        side = tuple(i for i, d in enumerate(row) if d == bit)
        yield [side, side, side if cat == "1" else universe]


def witness(h, rows, key):
    slots = []
    for row, digit in zip(rows[:h], key):
        selected = tuple(g for g, d in enumerate(row) if d == digit)
        slots.extend([selected, selected])
    for U, V in product(sides(rows[h], key[h]), sides(rows[h+1], key[h+1])):
        match = assign(slots + U + V)
        if match is not None:
            pairs = [sorted(match[2*i:2*i+2]) for i in range(h)]
            return pairs + [sorted(match[-6:-3]), sorted(match[-3:])]
    raise ValueError(f"No matching for h={h}, pattern {key}")


def validate(h, rows, key, bundles):
    # Validate from the original words, without using the slot construction.
    partition(bundles, h)
    for i, B in enumerate(bundles):
        if i < h:
            require(len(B) == 2 and all(rows[i][g] == key[i] for g in B), (key, i))
        else:
            # Every critical pair compatible with this reply has exactly
            # int(key[i]) members in the test. Exclude all such pairs in B.
            for x, y in combinations(B, 2):
                count = int(rows[i][x]) + int(rows[i][y])
                require(count != int(key[i]), ("critical pair", h, key, x, y))


def generate():
    templates()
    all_cases = {"1": small8()}
    for h, rows in plans():
        cases = {}
        for key in words(h + 2):
            B = witness(h, rows, key)
            validate(h, rows, key, B)
            cases[key] = B
        require(len(cases) == 9 * 3**h, ("case count", h))
        print(f"2n+2  h={h}  class and category choices={len(cases)}")
        all_cases[str(h)] = cases
    return all_cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit", type=Path, help="write a fresh copy at a new path")
    args = parser.parse_args()
    verified = generate()
    text = json.dumps(verified, sort_keys=True, separators=(",", ":")) + "\n"
    if args.emit is not None:
        with args.emit.open("x", encoding="utf-8") as f:
            f.write(text)
    else:
        require((HERE / "witnesses.json").read_text(encoding="utf-8") == text,
                "stored witnesses differ from regenerated ones")
    print(f"PASS. Verified {sum(map(len, verified.values()))} complete allocations for 2n+2.")


if __name__ == "__main__":
    main()
