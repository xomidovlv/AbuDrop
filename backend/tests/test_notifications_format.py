"""Pure formatting test. Imports the service module, so it needs httpx and sqlalchemy installed."""
import unittest

try:
    from app.services.notifications import format_new_skins
    HAS_DEPS = True
except ImportError:  # pragma: no cover
    HAS_DEPS = False


@unittest.skipUnless(HAS_DEPS, "httpx/sqlalchemy not installed")
class FormatTests(unittest.TestCase):
    def test_short_list(self):
        text = format_new_skins(["A", "B"])
        self.assertIn("• A", text)
        self.assertNotIn("yana", text)

    def test_long_list_is_truncated_with_count(self):
        text = format_new_skins([f"S{i}" for i in range(13)])
        self.assertIn("…va yana 3 ta", text)
        self.assertEqual(text.count("•"), 10)


if __name__ == "__main__":
    unittest.main()
