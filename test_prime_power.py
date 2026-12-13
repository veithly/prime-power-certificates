import unittest
from dataclasses import replace
from math import gcd, isqrt

from prime_power import Certificate, certify, verify


def trial(n):
    return n >= 2 and all(n % k for k in range(2, isqrt(n) + 1))


class TestPrimePower(unittest.TestCase):
    def test_exhaustive(self):
        # Exhaust bases far enough to find a generator for every eligible prime.
        for n in range(3, 5001, 2):
            for ell in (2, 3, 5, 7, 11):
                power = 1
                while (n - 1) % (power * ell) == 0:
                    power *= ell
                if not trial(n):
                    # Composite search does not require full base exhaustion.
                    self.assertIsNone(certify(n, ell, max_base=20), (n, ell))
                    continue
                cert = certify(n, ell, max_base=n-1)
                self.assertEqual(cert is not None, power**3 > n, (n, ell))
                if cert:
                    self.assertTrue(verify(n, cert))

    def test_cube_root_region(self):
        # 16^2 < 593 < 16^3 and 16 is the exact 2-part of 592.
        n = 593
        c = certify(n)
        self.assertEqual(c.exponent, 4)
        self.assertTrue(verify(n, c))
        self.assertTrue(trial(n))

    def test_modular_checks_alone_would_be_unsound(self):
        # 17*97 passes both order tests at base 12; the discriminant is 25.
        n = 1649
        b = pow(12, (n-1)//2, n)
        self.assertEqual(gcd(b-1, n), 1)
        self.assertEqual(pow(b, 2, n), 1)
        self.assertFalse(verify(n, Certificate(n, 2, 4, 12)))

    def test_zero_residue(self):
        # d=16, (257-1)/d = 16 -> choose s=16 and v=0.
        self.assertTrue(verify(257, Certificate(257, 2, 4, 3)))

    def test_large_examples(self):
        for ell, e, k in [(2, 128, 21), (3, 90, 44), (7, 45, 10)]:
            n = k * ell**e + 1
            c = certify(n, ell)
            self.assertGreater(n.bit_length(), 100)
            self.assertTrue(verify(n, c))
            self.assertEqual(c.exponent, e)

    def test_mutations(self):
        c = certify(257)
        for bad in [None, 7, replace(c, n=259), replace(c, prime=4),
                    replace(c, exponent=0), replace(c, exponent=10**10),
                    replace(c, exponent=True), replace(c, base=257),
                    replace(c, base=1), replace(c, base=4)]:
            self.assertFalse(verify(257, bad))
        self.assertFalse(verify(259, c))

    def test_pseudoprimes_and_small_inputs(self):
        for n in (-1, 0, 1, 2, 4, 341, 561, 1105, 1729, 2465, 2821, 6601,
                  3215031751, 341550071728321, 3825123056546413051):
            for ell in (2, 3, 5, 7, 11):
                self.assertIsNone(certify(n, ell))
        self.assertIsNone(certify(257, max_base=1))
        self.assertIsNone(certify(47))  # prime but 2^3 <= 47
        self.assertRaises(ValueError, certify, 17, 4)
        self.assertRaises(ValueError, certify, 17, 65537)
        self.assertRaises(TypeError, certify, 17.0)


if __name__ == '__main__':
    unittest.main()
