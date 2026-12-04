"""Exact supplementary checks for the paper; Python 3.10+, standard library only.

These finite checks do not replace the proof for all primes and all radii.
"""

from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import gcd, isqrt, lcm
from pathlib import Path
import argparse
import json

if not __debug__:
    raise RuntimeError("Run without -O; this verifier uses exact assertions.")

ROOT = Path(__file__).resolve().parent
SOURCE_SHA256 = "50f1f6a5f9598aa3997b7fcd1f585a9576400aaffaaef2330505de5a1fd46b20"


def prime_factors(n):
    out = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            out.append(p)
            while n % p == 0:
                n //= p
        p = 3 if p == 2 else p + 2
    if n > 1:
        out.append(n)
    return out


def valuation(n, p):
    assert n != 0
    n = abs(n)
    e = 0
    while n % p == 0:
        e += 1
        n //= p
    return e


def e2(x):
    return sum(t*t for t in x) - sum(a*b for a, b in combinations(x, 2))


def check_quadruple(r):
    assert len(r) == 4 and min(r) > 0
    assert gcd(*r) == 1, r
    common = lcm(*r)
    x = tuple(common // a for a in r)
    assert gcd(*x) == 1 and e2(x) == 0, r
    hits = Counter()
    for p in sorted({p for a in r for p in prime_factors(a) if p % 3 == 2}):
        orders = sorted(valuation(a, p) for a in r)
        exponent = orders[-1]
        assert exponent > 0 and exponent % 2 == 0, (r, p, orders)
        assert orders == [0, exponent, exponent, exponent], (r, p, orders)

        # Check the intermediate norm identity as an independent certificate.
        units = [a for a in x if a % p]
        multiples = [a for a in x if a % p == 0]
        assert len(units) == 3 and len(multiples) == 1
        a, b, c = units
        d = multiples[0]
        u, v = a-c, b-c
        norm = u*u-u*v+v*v
        factor = 3*c+u+v-d
        assert (u, v) != (0, 0) and norm == d*factor
        assert factor % p != 0 and valuation(norm, p) == exponent
        hits[p] += 1
    return hits


def polynomial_identity_check():
    # Sparse exact polynomial arithmetic in u,v,c,d, with integer coefficients.
    def add(a, b):
        out = Counter(a)
        out.update(b)
        return {k: v for k, v in out.items() if v}

    def scale(a, n):
        return {k: n*v for k, v in a.items() if n*v}

    def mul(a, b):
        out = Counter()
        for i, x in a.items():
            for j, y in b.items():
                out[tuple(a+b for a, b in zip(i, j))] += x*y
        return {k: v for k, v in out.items() if v}

    u, v, c, d = [{tuple(int(i == j) for i in range(4)): 1} for j in range(4)]
    xs = [add(c, u), add(c, v), c, d]
    left = {}
    for x in xs:
        left = add(left, mul(x, x))
    for x, y in combinations(xs, 2):
        left = add(left, scale(mul(x, y), -1))
    norm = add(add(mul(u, u), scale(mul(u, v), -1)), mul(v, v))
    factor = add(add(add(scale(c, 3), u), v), scale(d, -1))
    right = add(norm, scale(mul(d, factor), -1))
    assert left == right


def finite_field_check(bound):
    tested = 0
    for p in range(2, bound+1):
        if p % 3 != 2 or prime_factors(p) != [p]:
            continue
        for a in range(p):
            for b in range(p):
                assert ((a*a-a*b+b*b) % p == 0) == (a == b == 0), (p, a, b)
                tested += 1
    return tested


def curvature_quadruples(bound):
    # Exhaustively generate 1 <= a <= b <= c <= d <= bound using the quadratic
    # equation for d. This search is independent of the published radii table.
    for a in range(1, bound+1):
        for b in range(a, bound+1):
            for c in range(b, bound+1):
                s = a+b+c
                disc = 3*(s*s-2*(a*a+b*b+c*c))
                if disc < 0:
                    continue
                root = isqrt(disc)
                if root*root != disc:
                    continue
                for num in sorted({s-root, s+root}):
                    if num % 2:
                        continue
                    d = num//2
                    if c <= d <= bound and gcd(a, b, c, d) == 1:
                        yield (a, b, c, d)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--curvature-bound", type=int, default=120)
    parser.add_argument("--prime-bound", type=int, default=200)
    args = parser.parse_args()
    assert args.curvature_bound >= 1 and args.prime_bound >= 2
    polynomial_identity_check()
    residues = finite_field_check(args.prime_bound)

    data = (ROOT/"data"/"b390148.txt").read_bytes()
    assert sha256(data).hexdigest() == SOURCE_SHA256, "Published data hash differs"
    rows = [tuple(map(int, s.split())) for s in data.decode("utf-8").splitlines()
            if s.strip() and not s.lstrip().startswith("#")]
    assert all(i == j for j, (i, _) in enumerate(rows, 1))
    values = [v for _, v in rows]
    assert len(values) % 4 == 0
    counts = Counter()
    for i in range(0, len(values), 4):
        counts.update(check_quadruple(tuple(values[i:i+4])))

    generated = 0
    generated_hits = Counter()
    for x in curvature_quadruples(args.curvature_bound):
        common = lcm(*x)
        r = tuple(common // a for a in x)
        generated_hits.update(check_quadruple(r))
        generated += 1

    # Explicit p=2 and odd inert-prime examples; no numerical geometry is used.
    examples = [(3, 4, 12, 12), (21, 48, 48, 112), (129, 192, 192, 2752),
                (39, 75, 75, 325), (273, 363, 363, 11011)]
    for r in examples:
        check_quadruple(r)
    result = {
        "arithmetic": "exact integers; no floating point or third-party libraries",
        "symbolic_polynomial_identity": "passed",
        "finite_field_pairs_checked": residues,
        "prime_bound": args.prime_bound,
        "published_quadruples_checked": len(values)//4,
        "published_inert_prime_occurrences": dict(sorted(counts.items())),
        "curvature_bound": args.curvature_bound,
        "exhaustive_curvature_quadruples_checked": generated,
        "generated_inert_prime_occurrences": dict(sorted(generated_hits.items())),
        "explicit_examples_checked": len(examples),
        "source_data_sha256": SOURCE_SHA256,
        "scope": "Finite checks supplement the general proof in paper.md.",
    }
    output = ROOT/"results"/"verification.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
