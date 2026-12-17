"""Exact modern model of weekday recurrence and Nicaea Canon 20.
Not a liturgical calendar calculator, historical reconstruction or physical theory.
Day 1 is Easter Sunday; 50 inclusive days contain 49 intervening intervals.
"""
from fractions import Fraction as F

N = 7
I = tuple(tuple(int(i == j) for j in range(N)) for i in range(N))
U = tuple(tuple(int(i == (j + 1) % N) for j in range(N)) for i in range(N))

def mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(N))
                       for j in range(N)) for i in range(N))

def phase(d):
    return (d - 1) % N

def canon20(d):
    return 1 <= d <= 50 or phase(d) == 0

def validate():
    powers = [I]
    for _ in range(49):
        powers.append(mm(U, powers[-1]))
    pi = tuple(tuple(sum(powers[k][i][j] for k in range(N)) * F(1, 7)
                     for j in range(N)) for i in range(N))
    assert powers[7] == powers[49] == I
    assert mm(tuple(zip(*U)), U) == I
    assert mm(pi, pi) == pi == tuple(zip(*pi))
    assert mm(U, pi) == pi
    assert sum(pi[i][i] for i in range(N)) == 1
    checks = [(i + 7) % 7 == i and (i + 49) % 7 == i for i in range(7)]
    checks += [canon20(i) for i in range(1, 51)]
    checks += [phase(1) == phase(50), canon20(-6), canon20(57),
               not canon20(51), not canon20(0)]
    assert all(checks)
    print("PASS", len(checks), "calendar checks; U^7=U^49=I, U^T U=I, "
          "Pi^2=Pi=Pi^T, U Pi=Pi, rank Pi=1; exact rational arithmetic")

if __name__ == "__main__":
    validate()
