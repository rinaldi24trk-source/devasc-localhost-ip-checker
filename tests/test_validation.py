
import unittest
from app import validate_ip


class TestIPValidation(unittest.TestCase):

    def test_valid_ipv4(self):
        result = validate_ip("8.8.8.8")
        self.assertEqual(result.version, 4)

    def test_valid_ipv6(self):
        result = validate_ip("2001:4860:4860::8888")
        self.assertEqual(result.version, 6)

    def test_invalid_ip(self):
        with self.assertRaises(ValueError):
            validate_ip("12345")

    def test_text_input(self):
        with self.assertRaises(ValueError):
            validate_ip("hai")

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            validate_ip("")


if __name__ == "__main__":
    unittest.main()
