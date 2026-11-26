import random
import sys
import unittest

from src.modules import i_nearest as I

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)


def S(n, x, y):
    return {"site_no": n, "x": x, "y": y}


class TestI(unittest.TestCase):
    def test_closest_simple(self):
        sites = [S(0, 0, 0), S(1, 10, 10), S(2, 11, 10), S(3, 100, 100)]
        self.assertEqual(I.closest_dc(sites), (1, 1, 2))
        self.assertEqual(I.closest_brute(sites), (1, 1, 2))

    def test_closest_tie_goes_to_smaller_sites(self):
        sites = [S(5, 0, 0), S(2, 1, 0), S(9, 50, 50), S(1, 50, 51), S(7, 0, 1)]
        # pairs (5,2), (5,7), (9,1) all have squared distance 1 -> smallest numbers win
        self.assertEqual(I.closest_dc(sites), (1, 1, 9))
        self.assertEqual(I.closest_brute(sites), (1, 1, 9))

    def test_closest_dc_equals_brute_random(self):
        rng = random.Random(3)
        for _ in range(25):
            n = rng.randint(2, 80)
            pts = {(rng.randint(0, 60), rng.randint(0, 60)) for _ in range(n)}
            sites = [S(i, x, y) for i, (x, y) in enumerate(pts)]
            if len(sites) < 2:
                continue
            self.assertEqual(I.closest_dc(sites), I.closest_brute(sites))

    def test_too_few_sites(self):
        self.assertEqual(I.solve_primary({"sites": [S(0, 1, 1)]})["status"], "TOO_FEW_SITES")

    def test_limbs_round_trip(self):
        for s in ("0", "7", "10000", "123456789012345678901234567890", "99999999"):
            self.assertEqual(I.from_limbs(I.to_limbs(s)), s)

    def test_karatsuba_equals_int(self):
        rng = random.Random(5)
        for digits in (1, 5, 40, 200, 700, 2500):
            a = "".join(rng.choice("0123456789") for _ in range(digits)).lstrip("0") or "0"
            b = "".join(rng.choice("0123456789") for _ in range(digits + 3)).lstrip("0") or "0"
            want = str(int(a) * int(b))
            self.assertEqual(I.from_limbs(I.karatsuba(I.to_limbs(a), I.to_limbs(b))), want)
            self.assertEqual(I.from_limbs(I.schoolbook(I.to_limbs(a), I.to_limbs(b))), want)

    def test_zero_and_all_nines(self):
        self.assertEqual(I.solve_primary({"x": "0", "y": "12345"})["product"], "0")
        n = "9" * 500
        self.assertEqual(I.solve_primary({"x": n, "y": n})["product"], str(int(n) * int(n)))

    def test_numbers_from_crates(self):
        crates = [{"crate_id": i, "serial": s} for i, s in ((1, 12), (2, 34567890), (3, 5), (4, 99999999))]
        x, y = I.numbers_from_crates(crates)
        self.assertEqual((x, y), ("0000001234567890", "0000000599999999"))

    def test_invariants(self):
        self.assertEqual(I.check_invariants({"x": "12", "y": "3"}, {"product": "36"}), [])
        self.assertTrue(I.check_invariants({"x": "12", "y": "3"}, {"product": "35"}))


if __name__ == "__main__":
    unittest.main()
