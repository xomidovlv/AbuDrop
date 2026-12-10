"""Runs only when the `cryptography` package is installed (skipped otherwise, and reported as skipped)."""
import importlib.util
import unittest

HAS_CRYPTO = importlib.util.find_spec("cryptography") is not None


@unittest.skipUnless(HAS_CRYPTO, "cryptography not installed")
class FernetTests(unittest.TestCase):
    def setUp(self):
        from cryptography.fernet import Fernet
        self.key = Fernet.generate_key().decode()

    def test_round_trip_and_ciphertext_differs(self):
        from app.core.crypto import decrypt_text, encrypt_text
        url = "https://steamcommunity.com/tradeoffer/new/?partner=1&token=abcdef"
        enc = encrypt_text(url, self.key)
        self.assertNotIn("abcdef", enc)
        self.assertEqual(decrypt_text(enc, self.key), url)

    def test_wrong_key_fails(self):
        from cryptography.fernet import Fernet
        from app.core.crypto import CryptoError, decrypt_text, encrypt_text
        enc = encrypt_text("x", self.key)
        with self.assertRaises(CryptoError):
            decrypt_text(enc, Fernet.generate_key().decode())

    def test_missing_key_rejected(self):
        from app.core.crypto import CryptoError, encrypt_text
        with self.assertRaises(CryptoError):
            encrypt_text("x", "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
