"""Run with: python -m unittest discover -s tests"""
import os
import tempfile
import unittest

from imagine import Imagine
from imagine.models import Status
from imagine.remote.http_client import HttpClient


class FakeServer(HttpClient):
    """Returns a fixed reply, so no API key or network access is needed."""

    def __init__(self, status, body=b""):
        self.status, self.body = status, body

    def post(self, endpoint, parameters, files=None, headers=None):
        return self.status, self.body


class TestStatus(unittest.TestCase):
    def test_known_codes_unchanged(self):
        self.assertIs(Status(200), Status.OK)
        self.assertIs(Status(503), Status.SERVICE_UNAVAILABLE)
        self.assertEqual(len(Status), 9)

    def test_unknown_code_does_not_raise(self):
        status = Status(502)
        self.assertEqual(status.value, 502)
        self.assertEqual(status.name, "UNKNOWN_502")
        self.assertIs(Status(502), status)
        self.assertNotEqual(status, Status.OK)

    def test_non_int_still_rejected(self):
        with self.assertRaises(ValueError):
            Status("502")
        with self.assertRaises(ValueError):
            Status(True)

    def test_every_feature_handles_unknown_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = os.path.join(tmp, "image.png")
            with open(image, "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\n")

            for code in (402, 403, 404, 413, 502, 504):
                client = Imagine("key", client=FakeServer(code))
                responses = [
                    client.generations("a cat"),
                    client.variations(image, "a cat"),
                    client.image_remix(image, "a cat"),
                    client.super_resolution(image),
                    client.in_painting(image, image, "a cat"),
                ]
                self._assert_failed(responses, code)

    def _assert_failed(self, responses, code):
        for response in responses:
            self.assertEqual(response.status.value, code)
            self.assertNotEqual(response.status, Status.OK)
            self.assertIsNone(response.data)
            with self.assertRaises(ValueError):
                response.get_or_throw()


if __name__ == "__main__":
    unittest.main()
