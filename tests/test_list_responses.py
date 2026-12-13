import unittest

import httpx

from geliver import ClientOptions, GeliverClient, Shipment
from geliver.client import GeliverError


class ListResponseTests(unittest.TestCase):
    def setUp(self):
        self.client = GeliverClient(ClientOptions(token="test"))
        self.addCleanup(self.client._client.close)

    def respond(self, payload):
        self.client._client._transport = httpx.MockTransport(
            lambda _: httpx.Response(200, json=payload)
        )

    def test_failed_purchase_is_not_replayed(self):
        for failure in (httpx.ReadTimeout("timeout"), httpx.Response(503, json={"message": "Unavailable"})):
            calls = []

            def handler(request):
                calls.append(request.method)
                if isinstance(failure, Exception):
                    raise failure
                return failure

            self.client._client._transport = httpx.MockTransport(handler)
            with self.assertRaises((httpx.ReadTimeout, GeliverError)):
                self.client.accept_offer("offer")
            self.assertEqual(calls, ["POST"])

    def test_balance_keeps_debt_and_checks_errors(self):
        body = {"result": True, "additionalMessage": "Success", "data": "150.75", "debt": "36.20"}
        self.respond(body)
        self.assertEqual(self.client.get_balance("org"), body)
        self.respond({"result": False, "message": "Invalid organization"})
        with self.assertRaisesRegex(GeliverError, "Invalid organization"):
            self.client.get_balance("org")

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
            "order": {"itemIDs": ["item-1"]},
            "customField": "preserved",
        }})
        shipment = self.client.get_shipment("shipment-1")
        self.assertIsInstance(shipment, Shipment)
        self.assertEqual(shipment.order.itemIDs, ["item-1"])
        self.assertEqual(shipment.trackingStatus.trackingStatusCode, "DELIVERED")
        self.assertEqual(shipment.offers.percentageCompleted, 100)
        self.assertEqual(shipment.offers.cheapest.id, "offer-1")
        self.assertEqual(shipment.customField, "preserved")
