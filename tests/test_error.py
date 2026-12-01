"""Run with: python -m unittest discover -s tests"""
import json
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


SERVER_ERROR = {
    "code": 1100,
    "error": "The sent request is invalid.",
    "message": "unsupported style_id",
    "status": "error",
}


class TestError(unittest.TestCase):
    def test_json_error_is_kept(self):
        body = json.dumps(SERVER_ERROR).encode()
        response = Imagine("key", client=FakeServer(400, body)).generations("a cat")

        self.assertEqual(response.status, Status.BAD_REQUEST)
        self.assertEqual(response.error, SERVER_ERROR)

    def test_error_is_in_get_or_throw_message(self):
        body = json.dumps(SERVER_ERROR).encode()
        response = Imagine("key", client=FakeServer(400, body)).generations("a cat")

        with self.assertRaises(ValueError) as ctx:
            response.get_or_throw()
        self.assertIn("unsupported style_id", str(ctx.exception))

    def test_plain_text_error_is_kept(self):
        body = b"<html><body>503 Service Unavailable</body></html>"
        response = Imagine("key", client=FakeServer(503, body)).generations("a cat")

        self.assertEqual(response.status, Status.SERVICE_UNAVAILABLE)
        self.assertEqual(response.error, body.decode())

    def test_empty_error_is_none(self):
        response = Imagine("key", client=FakeServer(500, b"")).generations("a cat")

        self.assertEqual(response.status, Status.INTERNAL_SERVER_ERROR)
        self.assertIsNone(response.error)

    def test_success_has_no_error(self):
        response = Imagine("key", client=FakeServer(200, b"\x89PNG")).generations("a cat")

        self.assertEqual(response.status, Status.OK)
        self.assertIsNone(response.error)
        self.assertEqual(response.get_or_throw().bytes, b"\x89PNG")

    def test_every_feature_keeps_the_error(self):
        body = json.dumps(SERVER_ERROR).encode()
        client = Imagine("key", client=FakeServer(400, body))
        with tempfile.TemporaryDirectory() as tmp:
            image = os.path.join(tmp, "image.png")
            with open(image, "wb") as f:
                f.write(b"\x89PNG\r\n\x1a\n")

            responses = [
                client.generations("a cat"),
                client.variations(image, "a cat"),
                client.image_remix(image, "a cat"),
                client.super_resolution(image),
                client.in_painting(image, image, "a cat"),
            ]
        for response in responses:
            self.assertEqual(response.error, SERVER_ERROR)


if __name__ == "__main__":
    unittest.main()
