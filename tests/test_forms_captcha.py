"""submit_form on forms that require hCaptcha. No network."""

import unittest
from unittest.mock import patch

import requests

from paubox import PauboxFormsClient

FORM_ID = "550e8400-e29b-41d4-a716-446655440000"
REQUIRED = b'{"message":"This form needs an hCaptcha check.","code":"captcha_required"}'


def _response(status, body=b""):
    response = requests.Response()
    response.status_code = status
    response._content = body
    response.url = "https://api.paubox.com/v1/forms"
    return response


class SubmitFormCaptchaTest(unittest.TestCase):
    def submit(self, answers, api_key="key"):
        """Submit against (status, body) answers; return the error and the keys sent."""
        client = PauboxFormsClient(api_key=api_key)
        error = None
        with patch("paubox.forms.requests.post") as post:
            post.side_effect = [_response(*answer) for answer in answers]
            try:
                client.submit_form(FORM_ID, {"first_name": "Jane"})
            except Exception as raised:  # handle_error picks the class
                error = raised
        for call in post.call_args_list:
            self.assertEqual(call.kwargs["json"], {"form_data": {"first_name": "Jane"}})
        return error, [
            call.kwargs["headers"].get("Authorization") for call in post.call_args_list
        ]

    def test_ordinary_form_is_not_sent_the_key(self):
        self.assertEqual(self.submit([(201,)]), (None, [None]))

    def test_key_is_sent_once_the_form_requires_captcha(self):
        self.assertEqual(
            self.submit([(422, REQUIRED), (201,)]), (None, [None, "Bearer key"])
        )

    def test_raises_when_the_key_cannot_access_the_form(self):
        error, keys = self.submit([(422, REQUIRED), (422, REQUIRED)])
        self.assertIsNotNone(error)
        self.assertEqual(len(keys), 2)

    def test_key_is_not_sent_otherwise(self):
        for api_key, status, body in [
            (None, 422, REQUIRED),
            ("", 422, REQUIRED),
            ("key", 422, b'{"message":"x","code":"captcha_failed"}'),
            ("key", 422, b"plain text"),
            ("key", 422, b"[]"),
            ("key", 404, REQUIRED),
        ]:
            with self.subTest(api_key=api_key, status=status, body=body):
                error, keys = self.submit([(status, body)], api_key=api_key)
                self.assertIsNotNone(error)
                self.assertEqual(keys, [None])


if __name__ == "__main__":
    unittest.main()
