import unittest

import httpx
from geliver import ClientOptions, CurrentOrganization, GeliverClient


class OrganizationTests(unittest.TestCase):
    def test_get_current_organization(self):
        for sender_id in ("sender-1", None):
            with self.subTest(sender_id=sender_id):
                def respond(request):
                    self.assertEqual(request.method, "GET")
                    self.assertEqual(request.url.path, "/api/v1/organizations/me")
                    self.assertEqual(request.headers["Authorization"], "Bearer test")
                    return httpx.Response(200, json={"result": True, "data": {
                        "organizationID": "org-1", "defaultSenderAddressID": sender_id,
                    }})

                client = GeliverClient(ClientOptions(token="test"))
                client._client._transport = httpx.MockTransport(respond)
                with client._client:
                    org = client.get_current_organization()
                self.assertIsInstance(org, CurrentOrganization)
                self.assertEqual(org.organizationID, "org-1")
                self.assertEqual(org.defaultSenderAddressID, sender_id)
