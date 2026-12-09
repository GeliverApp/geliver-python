import json
import unittest
from unittest.mock import patch

import httpx
from geliver import ClientOptions, GeliverClient, verify_webhook


class WebhookTests(unittest.TestCase):
    def test_backend_vector(self):
        body = b'{"x":1}'
        headers = {
            "x-geliver-signature": "v1=6ba2ba74a63da70c48428ef13db428c27dbf0d07119b151d8b63612e5261ad65",
            "X-Geliver-Delivery-Id": "delivery",
            "X-Geliver-Timestamp": "1700000000",
        }
        with patch("geliver.webhooks.time.time", return_value=1700000000) as clock:
            self.assertTrue(verify_webhook(body, headers, secret="secret"))
            self.assertFalse(verify_webhook(body + b" ", headers, secret="secret"))
            self.assertFalse(verify_webhook(body, headers, secret="wrong"))
            self.assertFalse(verify_webhook(body, {}, secret="secret"))
            self.assertFalse(verify_webhook(body, headers))
            for key, value in [("X-Geliver-Delivery-Id", "other"), ("x-geliver-signature", "v2=00"),
                               ("x-geliver-signature", "v1=" + "z" * 64)]:
                self.assertFalse(verify_webhook(body, {**headers, key: value}, secret="secret"))
            for delta in [-301, -300, 300, 301]:
                clock.return_value = 1700000000 + delta
                self.assertEqual(verify_webhook(body, headers, secret="secret"), abs(delta) <= 300)
        self.assertTrue(verify_webhook(body, {}, enable_verification=False))

    def test_signed_delivery_request(self):
        def respond(request):
            self.assertEqual((request.method, request.url.path), ("PUT", "/api/v1/webhook"))
            self.assertEqual(json.loads(request.content), {"id": "hook-1"})
            return httpx.Response(200, json={"result": True})

        client = GeliverClient(ClientOptions(token="test"))
        client._client._transport = httpx.MockTransport(respond)
        with client._client:
            client.test_webhook_by_id("hook-1")
