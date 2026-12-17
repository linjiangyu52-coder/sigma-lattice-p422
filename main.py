import os
from math import gcd, isqrt

# Sigma lattice: exact divisor sums for up to 128 integers below 2^62.
# Deterministic Miller-Rabin (7 bases, valid below 2^64) decides primality;
# Brent's batched-gcd rho splits composites; a square shortcut and a
# per-run memo keep repeated or squared inputs off the rho path.


def prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while not d & 1:
        d >>= 1
        s += 1
    if n < 1681:
        return True
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def split(n):
    """One nontrivial factor of composite n, via Brent's rho."""
    seed = 1
    while True:
        seed += 1
        y, c, g, r, q = seed, seed * 7 + 1, 1, 1, 1
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(256, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g, k = gcd(q, n), k + 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g


def sigma(n, memo):
    if n in memo:
        return memo[n]
    fac, stack = {}, [n]
    while stack:
        x = stack.pop()
        if x == 1:
            continue
        r = isqrt(x)
        if r * r == x and prime(r):
            fac[r] = fac.get(r, 0) + 2
        elif prime(x):
            fac[x] = fac.get(x, 0) + 1
        elif x % 2 == 0:
            stack += [2, x // 2]
        else:
            d = split(x)
            stack += [d, x // d]
    out = 1
    for p, e in fac.items():
        out *= (p ** (e + 1) - 1) // (p - 1)
    memo[n] = out
    return out


def main():
    src = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    dst = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dst, exist_ok=True)
    for name in os.listdir(src):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(src, name), "rb") as fh:
            nums = list(map(int, fh.read().split()))
        memo = {}
        lines = [str(sigma(x, memo)) for x in nums[1:1 + nums[0]]]
        with open(os.path.join(dst, name[:-3] + ".out"), "w") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
