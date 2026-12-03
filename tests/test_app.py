import unittest

from src.app import get_response


class TestApp(unittest.TestCase):
    def test_health(self):
        self.assertEqual(
            get_response("/health"),
            (200, {"status": "ok"})
        )

    def test_add(self):
        self.assertEqual(
            get_response("/add?a=2&b=3"),
            (200, {"result": 5})
        )

    def test_invalid_number(self):
        status, body = get_response("/add?a=text&b=3")
        self.assertEqual(status, 400)
