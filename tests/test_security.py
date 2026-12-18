import unittest

from backend.security import LoginAttemptLimiter, normalize_origin


class NormalizeOriginTests(unittest.TestCase):
    def test_normalizes_origins_and_referers(self):
        self.assertEqual(
            normalize_origin("https://FEIM.NETLIFY.APP:443", origin_header=True),
            "https://feim.netlify.app",
        )
        self.assertEqual(
            normalize_origin("https://feim.netlify.app/admin?tab=users"),
            "https://feim.netlify.app",
        )

    def test_rejects_null_malformed_and_path_in_origin_header(self):
        for value in ("null", "https://user@feim.netlify.app", "https://feim.netlify.app/admin", "not a url"):
            with self.subTest(value=value):
                self.assertIsNone(normalize_origin(value, origin_header=True))


class LoginAttemptLimiterTests(unittest.TestCase):
    def test_limits_attempts_and_expires_them(self):
        now = [0.0]
        limiter = LoginAttemptLimiter(2, 60, clock=lambda: now[0])

        self.assertTrue(limiter.allowed("192.0.2.1"))
        limiter.record("192.0.2.1")
        limiter.record("192.0.2.1")
        self.assertFalse(limiter.allowed("192.0.2.1"))

        now[0] = 61.0
        self.assertTrue(limiter.allowed("192.0.2.1"))

    def test_caps_tracked_clients(self):
        limiter = LoginAttemptLimiter(2, 60, max_clients=2, clock=lambda: 0.0)
        for ip in ("192.0.2.1", "192.0.2.2", "192.0.2.3"):
            limiter.record(ip)

        self.assertEqual(len(limiter._attempts), 2)


if __name__ == "__main__":
    unittest.main()
