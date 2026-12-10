import unittest

import httpx

from geliver import ClientOptions, GeliverClient
from geliver.client import GeliverError


class ListResponseTests(unittest.TestCase):
    def setUp(self):
        self.client = GeliverClient(ClientOptions(token="test"))
        self.addCleanup(self.client._client.close)

    def respond(self, payload):
        self.client._client._transport = httpx.MockTransport(
            lambda _: httpx.Response(200, json=payload)
        )

    def test_lists_without_pagination(self):
        cases = [
            (self.client.list_cities, ("TR",), "cityCode", "34"),
            (self.client.list_districts, ("TR", "34"), "districtID", 42),
            (self.client.list_provider_accounts, (), "providerCode", "PTT"),
            (self.client.list_webhooks, (), "type", "TRACK_UPDATED"),
            (self.client.list_parcel_templates, (), "id", "template-1"),
        ]
        for method, args, field, value in cases:
            with self.subTest(method=method.__name__):
                self.respond({"result": True, "additionalMessage": "OK", "data": [{field: value}]})
                response = method(*args)
                self.assertTrue(response.result)
                self.assertEqual(response.additionalMessage, "OK")
                self.assertEqual(getattr(response.data[0], field), value)
                self.respond({"result": True, "data": []})
                self.assertEqual(method(*args).data, [])

    def test_addresses_keep_pagination_and_support_bare_lists(self):
        self.respond({"result": True, "page": 2, "totalRows": 5, "data": [{"name": "Customer"}]})
        page = self.client.list_addresses(page=2)
        self.assertEqual((page.page, page.totalRows, page.data[0].name), (2, 5, "Customer"))
        self.respond([{"id": "address-1"}])
        self.assertEqual(self.client.list_addresses().data[0].id, "address-1")

    def test_unsuccessful_list_raises_api_error(self):
        self.respond({"result": False, "message": "Invalid country"})
        with self.assertRaisesRegex(GeliverError, "Invalid country"):
            self.client.list_cities("XX")

    def test_get_shipment_decodes_nested_tracking_and_offers(self):
        self.respond({"result": True, "data": {
            "id": "shipment-1", "trackingStatus": {"trackingStatusCode": "DELIVERED"},
            "offers": {"percentageCompleted": "100", "cheapest": {"id": "offer-1"}},
            "customField": "preserved",
        }})
        shipment = self.client.get_shipment("shipment-1")
        self.assertEqual(shipment.trackingStatus.trackingStatusCode, "DELIVERED")
        self.assertEqual(shipment.offers.percentageCompleted, 100)
        self.assertEqual(shipment.offers.cheapest.id, "offer-1")
        self.assertEqual(shipment.customField, "preserved")
