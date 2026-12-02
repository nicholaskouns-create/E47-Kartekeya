"""Exact spectral check of the E47 matrix-sign Newton comparison."""
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import prod
import json


def main():
    tolerance = F(1, 10**13)
    casimir = tuple(j * (j + 1) for j in range(7))
    dimensions = tuple(
        (2 * j + 1) * sum(abs(k - 2) <= j <= k + 2 for k in range(5))
        for j in range(7)
    )
    spectrum = tuple(((c - 6) * (c - 30)) ** 2 for c in casimir)
    mask = tuple(int(a == 0) for a in spectrum)
    delta, limit = min(a for a in spectrum if a), max(spectrum)
    assert (sum(dimensions), sum(d * p for d, p in zip(dimensions, mask))) == (125, 47)
    assert all(F(prod(c - r for r in (0, 2, 12, 20, 31, 42)), 1814400) == p
               for c, p in zip(casimir, mask))
    assert (delta, limit) == (11664, 186624)
    assert F(delta + limit, 2) == 99144

    def newton_bound(n):
        a = F(15, 16) ** (2**n)
        return a / (1 - a)

    xs = [1 - F(2 * a, delta) for a in spectrum]
    for n in range(10):
        assert all(x != 0 for x in xs)
        assert max(abs((1 + x) / 2 - p) for x, p in zip(xs, mask)) == newton_bound(n)
        if n < 9:
            xs = [(x + 1 / x) / 2 for x in xs]

    def richardson(n):
        return max(abs((1 - F(a, 99144))**n - p) for a, p in zip(spectrum, mask))

    def reciprocal(n):
        return F(1, 5)**n

    def scientific(value):
        with localcontext() as ctx:
            ctx.prec = 20
            return f"{Decimal(value.numerator) / Decimal(value.denominator):.12E}"

    results = {}
    for name, n, err in (
        ("newton", 9, newton_bound), ("richardson", 240, richardson),
        ("reciprocal_real", 19, reciprocal),
    ):
        before, after = err(n - 1), err(n)
        assert before >= tolerance > after
        results[name] = dict(first_step=n, previous_residual=scientific(before),
                             residual=scientific(after))
    assert all(richardson(n) == F(15, 17)**n for n in (0, 1, 2, 239, 240))
    print(json.dumps(dict(status="PASS", dimension=125, kept=47, complement=78,
                          delta=delta, Lambda=limit, threshold="1E-13", results=results),
                     indent=2))


if __name__ == "__main__":
    main()
