#!/usr/bin/env python3
"""Exact reproducible verification of the A228943 strict-increase counterexample.

Run:
    python3 verify_A228943.py

The script does three independent jobs:
1. enumerates every positive integer <= 735134400 whose prime factors are an
   initial segment of the primes with nonincreasing exponents, then scans those
   candidates in increasing order for divisor-count records;
2. confirms that the 65th and 66th resulting highly composite numbers are
   698377680 and 735134400;
3. uses an exact odd-only Eratosthenes sieve to count unordered prime pairs
   p <= q with p+q equal to each of those numbers.

A standard elementary fact justifies step 1: in a highly composite number the
prime factors must be consecutive initial primes and their exponents must be
nonincreasing; otherwise moving one exponent to a smaller unused/underused prime
would give a smaller integer with the same number of divisors.
"""

import math
import numpy as np

LIMIT = 735_134_400
H65 = 698_377_680
H66 = 735_134_400
EXPECTED_COUNTS = (5_407_251, 5_347_980)

# More primes than can possibly occur in an initial-prime factorization below
# LIMIT: already 2*3*5*7*11*13*17*19*23*29 > LIMIT.
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def monotone_prime_exponent_numbers(limit):
    """Return (value, tau) for all initial-prime, nonincreasing-exponent n<=limit."""
    out = []

    def rec(pi, value, tau, max_exp):
        out.append((value, tau))
        if pi >= len(PRIMES):
            return
        p = PRIMES[pi]
        v = value
        for e in range(1, max_exp + 1):
            v *= p
            if v > limit:
                break
            rec(pi + 1, v, tau * (e + 1), e)

    rec(0, 1, 1, 40)
    return sorted(out)


def highly_composites_through(limit):
    candidates = monotone_prime_exponent_numbers(limit)
    records = []
    best_tau = 0
    for value, tau in candidates:
        if tau > best_tau:
            records.append((value, tau))
            best_tau = tau
    return candidates, records


def odd_sieve(n):
    """Boolean primality table for odd x<n; index i represents 2i+1."""
    size = n // 2
    sieve = np.ones(size, dtype=bool)
    if size:
        sieve[0] = False  # 1 is not prime
    root = math.isqrt(n)
    for p in range(3, root + 1, 2):
        if sieve[(p - 1) // 2]:
            sieve[(p * p - 1) // 2 :: p] = False
    return sieve


def count_unordered_prime_pairs_even(sieve, h):
    """Count p<=q, both prime, p+q=h, for even h>4 represented in sieve."""
    assert h % 2 == 0 and h > 4
    m = h // 2
    total = 0
    # For an odd prime p=2i+1 <= m, q=h-p=2(m-i)-1 is odd and its sieve
    # index is m-i-1.  The p=2 case is impossible for even h>4 because h-2
    # is an even composite.
    max_i = (m - 1) // 2
    prime_indices = np.flatnonzero(sieve[: max_i + 1])
    for lo in range(0, len(prime_indices), 2_000_000):
        ii = prime_indices[lo : lo + 2_000_000].astype(np.int64)
        total += int(np.count_nonzero(sieve[m - ii - 1]))
    return total


def brute_count_even(h):
    def prime(x):
        if x < 2:
            return False
        return all(x % d for d in range(2, math.isqrt(x) + 1))

    return sum(1 for p in range(2, h // 2 + 1) if prime(p) and prime(h - p))


def main():
    candidates, records = highly_composites_through(LIMIT)
    assert len(candidates) == 1199
    assert len(records) == 66
    assert records[64][0] == H65 and records[64][1] == 1280
    assert records[65][0] == H66 and records[65][1] == 1344
    print(f"generated {len(candidates)} monotone-exponent candidates <= {LIMIT}")
    print(f"found exactly {len(records)} divisor-count records through that bound")
    print(f"HCN(65)={H65}, tau={records[64][1]}")
    print(f"HCN(66)={H66}, tau={records[65][1]}")

    # Cross-check the pair-count indexing against trial division on small cases.
    small_sieve = odd_sieve(10_000)
    for h in range(6, 1000, 2):
        assert count_unordered_prime_pairs_even(small_sieve, h) == brute_count_even(h)
    print("PASS: small pair-count implementation cross-check for even 6<=h<1000")

    sieve = odd_sieve(LIMIT)
    # a(1)=a(2)=0 trivially; a(3)=1 because HCN(3)=4=2+2.  All later
    # highly composite numbers in this range are even and greater than 4.
    counts = [0, 0, 1] + [count_unordered_prime_pairs_even(sieve, h) for h, _ in records[3:]]

    # Regression check against the 49 terms displayed in the OEIS entry.
    oeis_first_49 = [
        0, 0, 1, 1, 1, 3, 4, 5, 6, 12,
        14, 18, 22, 39, 51, 68, 83, 112, 184, 251,
        315, 431, 527, 652, 768, 1011, 1128, 1305, 1836, 2344,
        3240, 4082, 4955, 5725, 8023, 8723, 10260, 11945, 16771, 21466,
        30280, 38583, 46645, 54789, 77430, 85067, 99199, 120742, 154753,
    ]
    assert counts[:49] == oeis_first_49
    print("PASS: recomputation matches all 49 terms displayed in the OEIS entry")

    c65, c66 = counts[64], counts[65]
    print(f"a(65)=count for {H65}: {c65}")
    print(f"a(66)=count for {H66}: {c66}")
    assert (c65, c66) == EXPECTED_COUNTS
    assert c66 < c65

    violations = [
        (n + 1, counts[n - 1], counts[n])
        for n in range(5, 66)
        if counts[n] <= counts[n - 1]
    ]
    assert violations == [(66, c65, c66)]
    print(f"PASS: a(5)<...<a(65), and the first strict-increase failure is at n=66")
    print(f"PASS: a(66)-a(65)={c66-c65}")


if __name__ == "__main__":
    main()
