import unittest
from base64 import b64decode
from datetime import datetime, timezone

from graduates import age, clean, one_sided, opened_by_pumpfun, usd

GRADUATED = "8ZptBBGxbbz/AADVY89oMtUELP0O9q6tKUkLuiWOloI1Z0lWFWsYE6byrYXBqJYoHTRb16aW/GgnhShfBJ2KMXJJ9888dVNumnLv"
OPENED_BY_A_WALLET = "8ZptBBGxbbz/fPqoBOKPkGAnKZS/SkAkAKJWMggLu3RNoBljls/1RKQK+QabiFf+q4GE+2h/Y0YYwDXaxDncGus7VZig8AAAAAAB"


class Graduates(unittest.TestCase):
    def test_only_pools_opened_by_pumpfun_count(self):
        # Two real pool accounts read from Solana on 21 Dec 2026, first 75 bytes.
        self.assertTrue(opened_by_pumpfun(b64decode(GRADUATED)))
        self.assertFalse(opened_by_pumpfun(b64decode(OPENED_BY_A_WALLET)))
        renumbered = bytearray(b64decode(GRADUATED))
        renumbered[9] = 1
        self.assertFalse(opened_by_pumpfun(bytes(renumbered)))

    def test_one_sided_needs_volume_and_missing_sells(self):
        self.assertTrue(one_sided(6916, 4))
        self.assertFalse(one_sided(3048, 2013))
        self.assertFalse(one_sided(6, 0))

    def test_formatting(self):
        now = datetime(2026, 12, 21, 22, 30, tzinfo=timezone.utc)
        self.assertEqual(age("2026-12-21T20:25:00Z", now), "2h05m")
        self.assertEqual([usd(n) for n in (950, 44792, 1.2e6)], ["$950", "$44.8K", "$1.2M"])
        self.assertEqual(clean("A\x1b[2J\nB", 12), "A[2JB")


if __name__ == "__main__":
    unittest.main()
