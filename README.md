# Prime-power certificates

A small deterministic primality verifier for odd integers **n ≥ 3** when you know
one prime-power factor **d = ℓᵉ** of **n − 1** with **d³ > n**. It does not
require the other factors of n − 1. No runtime dependencies; Python 3.10 or newer.

```python
from prime_power import Certificate, certify, verify

n = 593
proof = certify(n, prime=2)
assert proof == Certificate(n=593, prime=2, exponent=4, base=3)
assert verify(n, proof)

# Larger example. The search does not fully factor n-1.
n = 21 * 2**128 + 1
assert verify(n, certify(n))
```

`certify(n, prime=2, max_base=128)` extracts the complete power of the
chosen prime dividing n − 1 and tries bases from 2 through max_base, inclusive,
but below n. The supported prime range is 2 through 65,535, checked by trial
division. A returned certificate is exact. **None means inconclusive**, which
can happen for a prime outside this special family or if the search budget is
too small. `verify(n, cert)` checks a claim against the requested n; a False
result rejects only that certificate. It also accepts a smaller power than the
full ℓ-part if it still meets the conditions.

## Why the check is sufficient

This is a one-factor, cube-root version of the multiplicative-order primality
criterion. For a base a, set b = a^((n−1)/ℓ) modulo n. Require both
b^ℓ ≡ 1 (mod n) and gcd(b−1, n) = 1. For each prime p dividing n,
w = a^((n−1)/d) modulo p has order exactly d: its d-th power is one, and
its (d/ℓ)-th power is not one. Hence p ≡ 1 (mod d).

If n were composite, take such a prime p with cofactor n/p > 1. The cofactor
must also be 1 modulo d. Thus n = (1 + d·u)(1 + d·v) for positive integers
u and v. As n < d³, we get uv < d and u+v ≤ uv+1 ≤ d. Write

    (n−1)/d = s + d·t    with    1 ≤ s ≤ d.

Consequently s = u+v and t = uv, so a composite would have t > 0 and
s²−4t = (u−v)². The verifier rules out this last possibility by an integer
square-root check. Choosing **s = d** when the residue is zero is intentional.

The quadratic check matters: 1649 = 17·97 meets both modular tests with
d = 16 and base 12. The discriminant is 25, so verification correctly fails.
By contrast, 593 has 16² < 593 < 16³, demonstrating that the criterion can
certify primes outside the simpler square-root range.

## Tests

Run `python3 -m unittest -v`. Tests include trial-division comparisons for
every odd n from 3 through 4,999 against five bases ℓ, pseudoprimes, malformed
claims, the zero-residue boundary, and three examples above 100 bits.

This is not a general-purpose primality decision procedure or a constant-time
cryptographic implementation. Set application-specific input-size and work
limits before accepting untrusted integers.

MIT license.
