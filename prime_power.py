"""One-factor, cube-root primality certificates. Python 3.10+, no dependencies."""

from dataclasses import dataclass
from math import gcd, isqrt


@dataclass(frozen=True, slots=True)
class Certificate:
    """A claim for n, using prime**exponent dividing n-1 and a modular base."""

    n: int
    prime: int
    exponent: int
    base: int


def _small_prime(ell: int) -> bool:
    return (type(ell) is int and 2 <= ell <= 65535
            and all(ell % j for j in range(2, isqrt(ell) + 1)))


def _passes_discriminant(n: int, d: int) -> bool:
    # Write (n-1)/d = s + d*v, choosing 1 <= s <= d (not 0 <= s < d).
    v, residue = divmod((n - 1) // d - 1, d)
    s = residue + 1
    delta = s * s - 4 * v
    return v == 0 or delta < 0 or isqrt(delta) ** 2 != delta


def verify(n: int, cert: Certificate) -> bool:
    """True certifies the requested n. False means no proof from this input."""
    if type(n) is not int or n < 3 or n % 2 == 0 or type(cert) is not Certificate:
        return False
    if type(cert.n) is not int or cert.n != n:
        return False
    ell, e, a = cert.prime, cert.exponent, cert.base
    if not _small_prime(ell):
        return False
    if type(e) is not int or not 1 <= e < n.bit_length():
        return False
    if type(a) is not int or not 2 <= a < n:
        return False
    d = ell ** e
    if (n - 1) % d or d ** 3 <= n or not _passes_discriminant(n, d):
        return False
    b = pow(a, (n - 1) // ell, n)
    return gcd(b - 1, n) == 1 and pow(b, ell, n) == 1


def certify(n: int, prime: int = 2, *, max_base: int = 128) -> Certificate | None:
    """Search bases 2..max_base for a proof using the indicated factor of n-1.

    None does not mean composite. The prime must be in the range 2..65535.
    """
    if type(n) is not int or type(max_base) is not int:
        raise TypeError("n and max_base must be integers")
    if not _small_prime(prime):
        raise ValueError("prime must be a prime integer in [2, 65535]")
    if n < 3 or n % 2 == 0:
        return None
    x = n - 1
    e = 0
    while x % prime == 0:
        x //= prime
        e += 1
    if e == 0 or prime ** (3 * e) <= n:
        return None
    for a in range(2, min(n, max_base + 1)):
        c = Certificate(n, prime, e, a)
        if verify(n, c):
            return c
    return None
