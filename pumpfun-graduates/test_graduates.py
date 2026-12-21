import unittest
from datetime import datetime, timezone

from graduates import SOL, age, clean, graduate, usd


class Graduates(unittest.TestCase):
    def test_only_a_pump_mint_paired_with_sol_counts(self):
        pump, other = {"id": "14Hmzpump"}, {"id": "DezXAZ8z7Pnrn"}
        self.assertEqual(graduate({"tokens": [{"id": SOL}, pump]}), pump)
        self.assertIsNone(graduate({"tokens": [{"id": SOL}, other]}))
        self.assertIsNone(graduate({"tokens": [pump, other]}))

    def test_formatting(self):
        now = datetime(2026, 12, 21, 22, 30, tzinfo=timezone.utc)
        self.assertEqual(age("2026-12-21T20:25:00Z", now), "2h05m")
        self.assertEqual([usd(n) for n in (950, 44792, 1.2e6)], ["$950", "$44.8K", "$1.2M"])
        self.assertEqual(clean("A\x1b[2J\nB", 12), "A[2JB")


if __name__ == "__main__":
    unittest.main()
