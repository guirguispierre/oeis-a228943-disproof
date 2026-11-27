# oeis-a228943-disproof

Exact computational disproof of part (a) of the strict-increase conjecture in [OEIS A228943](https://oeis.org/A228943).

## Result

A228943 defines `a(n)` as the number of unordered decompositions of the `n`-th highly composite number `H(n) = A002182(n)` into a sum of two primes. The entry conjectures:

```text
(a) This sequence is strictly increasing beginning with n = 5.
```

The conjecture is false. The first failure occurs exactly at `n = 66`:

| `n` | `H(n)` | factorization | `tau(H(n))` | `a(n)` |
|---:|---:|---|---:|---:|
| 65 | 698,377,680 | `2^4 * 3^3 * 5 * 7 * 11 * 13 * 17 * 19` | 1280 | 5,407,251 |
| 66 | 735,134,400 | `2^6 * 3^3 * 5^2 * 7 * 11 * 13 * 17` | 1344 | 5,347,980 |

Thus

```text
a(66) - a(65) = 5,347,980 - 5,407,251 = -59,271 < 0.
```

The computation also verifies `a(5) < a(6) < ... < a(65)`, so this is the first violation.

## Exact verification method

`verify_A228943.py` performs the finite computation exactly:

1. Enumerates all positive integers up to 735,134,400 whose prime factorizations use an initial segment of the primes with nonincreasing exponents. There are only 1,199 such candidates. Every highly composite number occurs in this class: otherwise rearranging exponents onto smaller initial primes would give a smaller integer with the same divisor count.
2. Scans those candidates in increasing order for divisor-count records, finding exactly 66 records through the bound and identifying `H(65)` and `H(66)` above.
3. Constructs an exact odd-only sieve of Eratosthenes below 735,134,400.
4. Counts unordered prime pairs `p <= q` with `p+q=H(n)` exactly.
5. Cross-checks the pair-count implementation against trial division for every even `6 <= h < 1000` and reproduces all 49 terms displayed in the OEIS entry.

A separately written C++ implementation independently reproduces the two decisive counts.

## Reproduction

Python version, requiring only NumPy:

```sh
python3 verify_A228943.py
```

Expected essential output:

```text
generated 1199 monotone-exponent candidates <= 735134400
found exactly 66 divisor-count records through that bound
HCN(65)=698377680, tau=1280
HCN(66)=735134400, tau=1344
PASS: small pair-count implementation cross-check for even 6<=h<1000
PASS: recomputation matches all 49 terms displayed in the OEIS entry
a(65)=count for 698377680: 5407251
a(66)=count for 735134400: 5347980
PASS: a(5)<...<a(65), and the first strict-increase failure is at n=66
PASS: a(66)-a(65)=-59271
```

Independent C++ version:

```sh
g++ -O3 -march=native verify_A228943.cpp -o verify_A228943
./verify_A228943
```

Expected output:

```text
698377680 5407251
735134400 5347980
```

Both versions were rerun independently in the integrating parent session and produced these results.

## Scope and status audit

This disproof addresses only part (a) of the comment in A228943. It says nothing about part (b), the strongest-prime conjecture.

As of November 27, 2026, the public OEIS entry still presents strict increase as a conjecture and does not list this counterexample. A focused web search for the sequence number and the decisive count pair found no prior published counterexample. This is a focused audit, not an exhaustive literature review.

No OEIS editors or other external people have been contacted from this repository.
