# Geliver Python SDK

[![PyPI](https://img.shields.io/pypi/v/geliver.svg)](https://pypi.org/project/geliver/) [![Python Versions](https://img.shields.io/pypi/pyversions/geliver.svg)](https://pypi.org/project/geliver/)

Geliver Python SDK — official Python client for Geliver Kargo Pazaryeri (Shipping Marketplace) API.
Türkiye’nin e‑ticaret gönderim altyapısı için kolay kargo entegrasyonu sağlar.

• Dokümantasyon (TR/EN): https://docs.geliver.io
• Değişiklik geçmişi: `CHANGELOG.md`

---

## İçindekiler

- Kurulum
- Hızlı Başlangıç
- Adım Adım
- Webhooklar
- Testler
- Modeller
- Enum Kullanımı
- Notlar ve İpuçları

---

## Kurulum

- `pip install geliver`

---

## Akış (TR)

1. Geliver Kargo API tokenı alın (https://app.geliver.io/apitokens adresinden)
2. Gönderici adresi oluşturun (create_sender_address)
3. Gönderiyi alıcıyı ya ID ile ya da adres nesnesiyle vererek oluşturun
4. Teklifler tamamlanana kadar bekleyip en uygun teklifi kabul edin (accept_offer)
5. Barkod, takip numarası, etiket URL’leri Transaction içindeki Shipment’ten okunur
6. Test gönderilerinde her GET /shipments isteğinde kargo durumu bir adım ilerler; prod'da webhookları kullanın
7. Etiketleri indirin (PDF ve HTML dinamik etiket)
8. İadeyi oluşturup etiketi henüz satın almamak için `create_return_shipment`; iadeyi oluşturup etiketi hemen satın almak için `create_return_transaction` kullanın

### Gönderi adresi seçimi

Yeni gönderide alıcı için `recipientAddressID` veya satır içi `recipientAddress` alanlarından birini verin. Gönderici için `senderAddressID` veya `senderAddress` kullanabilirsiniz; ikisini de vermezseniz backend kurumun varsayılan gönderici adresini kullanır. Bu kural normal ve iade dahil tüm yeni gönderilerde ve tek adım etiket satın alma akışında geçerlidir.

---

## Hızlı Başlangıç

API token’ının bağlı olduğu organizasyonu `org = client.get_current_organization()` ile alabilirsiniz. `org.organizationID` organizasyonun kimliğidir. Varsayılan gönderici adresi tanımlı değilse `org.defaultSenderAddressID` değeri `None` olur.

```python
from geliver import GeliverClient, ClientOptions

client = GeliverClient(ClientOptions(token="YOUR_TOKEN"))

sender = client.create_sender_address({
    "name": "ACME Inc.", "email": "ops@acme.test", "phone": "+905051234567",
    "address1": "Hasan Mahallesi", "countryCode": "TR", "cityName": "Istanbul", "cityCode": "34",
    "districtName": "Esenyurt", "zip": "34020",
})

shipment = client.create_shipment_test({
    "senderAddressID": sender["id"],
    "recipientAddress": {"name": "John Doe", "email": "john@example.com", "phone": "+905051234568", "address1": "Atatürk Mahallesi", "countryCode": "TR", "cityName": "Istanbul", "cityCode": "34", "districtName": "Kadıköy", "zip": "34000"},
    # Request dimensions/weight must be strings
    "length": "10.0", "width": "10.0", "height": "10.0", "distanceUnit": "cm", "weight": "1.0", "massUnit": "kg",
    "order": {
        "orderNumber": "WEB-12345",
        # sourceIdentifier alanına mağazanızın tam adresini yazın (ör. https://magazam.com).
        "sourceIdentifier": "https://magazam.com",
        "totalAmount": "150",
        "totalAmountCurrency": "TRY",
    },
})
```

Canlı ortamda `client.create_shipment_test(...)` yerine `client.create_shipment(...)` kullanın.

---

## Türkçe Akış (TR)

1. Gönderici adresi oluşturma

Her gönderici adresi için tek seferlik yapılır. Oluşan gönderici adres ID'sini saklayıp tekrar kullanılır.

```python
from geliver import GeliverClient, ClientOptions

client = GeliverClient(ClientOptions(token="YOUR_TOKEN"))

sender = client.create_sender_address({
    "name": "ACME Inc.",
    "email": "ops@acme.test",
    "phone": "+905051234567",
    "address1": "Hasan Mahallesi",
    "countryCode": "TR",
    "cityName": "Istanbul",
    "cityCode": "34",
    "districtName": "Esenyurt",

    "zip": "34020",
})
```

2. Gönderi oluşturma ve teklif kabulü (alıcıyı inline vererek)

```python
shipment = client.create_shipment({
    "senderAddressID": sender["id"],
    "recipientAddress": {
        "name": "John Doe", "email": "john@example.com", "phone": "+905051234568",
        "address1": "Atatürk Mahallesi", "countryCode": "TR", "cityName": "Istanbul", "cityCode": "34",
        "districtName": "Esenyurt", "zip": "34020",
    },
    "length": "10.0", "width": "10.0", "height": "10.0", "distanceUnit": "cm",
    "weight": "1.0", "massUnit": "kg",
    "order": {
        "orderNumber": "WEB-12345",
        # sourceIdentifier alanına mağazanızın tam adresini yazın (ör. https://magazam.com).
        "sourceIdentifier": "https://magazam.com",
        "totalAmount": "150",
        "totalAmountCurrency": "TRY",
    },
})

# Etiketler bazı akışlarda create sonrasında hazır olabilir; varsa hemen indirin
pre_label = getattr(shipment, 'labelURL', None)
if pre_label:
    # Avoid extra GET by using direct URL
    with open('label_pre.pdf', 'wb') as f:
        f.write(client.download_label_by_url(shipment.labelURL))
pre_html_url = getattr(shipment, 'responsiveLabelURL', None) or getattr(shipment, 'responsiveLabelUrl', None)
if pre_html_url:
    with open('label_pre.html', 'w', encoding='utf-8') as f:
        f.write(client.download_responsive_label_by_url(shipment.responsiveLabelURL))

# Teklifler create yanıtındaki offers alanında gelir
offers = getattr(shipment, "offers", None)
if not offers or not offers.get("cheapest"):
    raise RuntimeError("Teklifler hazır değil; GET /shipments çağrısı ile tekrar kontrol edin.")

cheapest = offers["cheapest"]
tx = client.accept_offer(cheapest["id"])  # purchase label
print('Barcode:', getattr(tx.shipment, 'barcode', None))
print('Label URL:', getattr(tx.shipment, 'labelURL', None))
print('Tracking URL:', getattr(tx.shipment, 'trackingUrl', None)) # Bu alan bazı firmalarda gönderici şubesine teslimden veya kurye sizden teslim aldıktan sonra dolar. Bu sebeple webhook kullarak bu alanı alabilirsiniz.
```

## Alıcı ID'si ile oluşturma (recipientAddressID)

```python
from geliver import CreateShipmentWithRecipientID
created_direct = client.create_shipment(CreateShipmentWithRecipientID(
    senderAddressID=sender["id"],
    recipientAddressID=recipient["id"],
    providerServiceCode="MNG_STANDART",
    length="10.0", width="10.0", height="10.0", distanceUnit="cm",
    weight="1.0", massUnit="kg",
))
```

3. Alıcı adresi oluşturma

```python
recipient = client.create_recipient_address({
    "name": "John Doe", "email": "john@example.com",
    "address1": "Atatürk Mahallesi", "countryCode": "TR", "cityName": "Istanbul", "cityCode": "34",
    "districtName": "Kadıköy", "zip": "34000",
})
```

3. Test gönderilerinde durum ilerletme (prod'da webhook önerilir)

```python
"""Test gönderilerinde her GET /shipments çağrısı kargo durumunu bir adım ilerletir."""
for _ in range(5):
    import time; time.sleep(1)
    client.get_shipment(shipment.id)
final = client.get_shipment(shipment.id)
ts = getattr(final, 'trackingStatus', None)
print('Final status:', ts.get('trackingStatusCode') if ts else None, ts.get('trackingSubStatusCode') if ts else None)
```

---

## Referans gönderi olmadan kargo bana gelecek

Müşteriden size gelecek yeni gönderi için `create_shipment` isteğinde `isReturn=True` kullanın. İadede `recipientAddress` müşterinin kargonun alınacağı adresidir; `senderAddress` sizin teslim adresinizdir. Backend taşıyıcı için yönü ters çevirir. Aşağıdaki örnek sizin için varsayılan gönderici adresini kullanır. `test=True` yalnızca test içindir.

```python
shipment = client.create_shipment({
    'isReturn': True,
    'test': True,
    'recipientAddress': {
        'name': 'Müşteri Adı', 'email': 'customer@example.com', 'phone': '+905051234567',
        'address1': 'Örnek Mahallesi 1', 'countryCode': 'TR', 'cityCode': '34', 'districtName': 'Kadıköy', 'zip': '34000',
    },
    'length': '10', 'width': '10', 'height': '10', 'distanceUnit': 'cm', 'weight': '1', 'massUnit': 'kg',
})
```

Tipli istek kullanan çalıştırılabilir örnek: `GELIVER_TOKEN=... python examples/incoming_shipment.py`. Etiketi satın almak için teklif kabul akışını kullanın.

## Var olan gönderiye bağlı iade oluşturun

```python
returned = client.create_return_shipment(shipment.id, {})
print(returned.id)
```

Not:

- `create_return_shipment(...)` iadeyi oluşturur, etiketi satın almaz ve `Shipment` döner.
- Etiketi daha sonra satın almak isterseniz, teklif hazır olduğunda normal satın alma akışını `accept_offer(...)` ile kullanabilirsiniz.
- `providerServiceCode` yalnızca etiketi hemen satın alan iade akışında kullanılır; verilmezse orijinal gönderinin taşıyıcısı seçilir. Etiketi satın almadan iade oluştururken bu alan dikkate alınmaz.
- İade müşteriden orijinal göndericiye gider. `senderAddress` ile müşterinin kargonun alınacağı adresini değiştirebilirsiniz; verilmezse orijinal alıcı adresi kullanılır. Adresleri SDK tarafında ters çevirmeyin. Bu referanslı iade endpoint’i yalnızca inline `senderAddress` kabul eder; yeni gönderi oluşturmadaki `recipientAddress`, `recipientAddressID` ve `senderAddressID` seçenekleri burada geçerli değildir.
- `count` alanı opsiyoneldir (varsayılan `1`). Bu fonksiyon “tek shipment için tek iade” akışı içindir; genelde `1` kullanılmalıdır.

İadeyi oluşturup etiketi hemen satın almak için:

```python
tx = client.create_return_transaction(shipment.id, {
    'providerServiceCode': 'SURAT_STANDART',
})
print(tx.id)  # transaction id
print(getattr(tx.shipment, 'id', None))  # return shipment id, API döndürüyorsa
```

- `create_return_transaction(...)` iadeyi oluşturur, etiketi hemen satın alır ve `Transaction` döner.

## Webhooklar

Webhook oluşturma yanıtındaki `data.secret` yalnızca bir kez döner. Bu değeri alıcıda `GELIVER_WEBHOOK_SECRET` olarak saklayın. Doğrulama varsayılan olarak açıktır. Eski alıcı kodunda doğrulamayı kapatan seçeneği kaldırın. JSON'u ayrıştırmadan önce ham gövdeyi doğrulayın. SDK, `X-Geliver-Timestamp`, `X-Geliver-Delivery-Id` ve `X-Geliver-Signature` başlıklarıyla HMAC-SHA256 imzasını ve ±5 dakikalık zaman aralığını kontrol eder.

İmzalanan veri, UTF-8 olarak kodlanmış `timestamp + "." + deliveryID + "."` öneki ile ham gövde baytlarının birleşimidir. Anahtar `data.secret` metninin UTF-8 baytlarıdır. Backend sonucu `v1=<hex>` biçiminde gönderir. Geçersiz imzayı 401 ile reddedin. İmzasız eski bir aboneliği imzalı kullanmak için yeniden oluşturun.

**Tekrar teslimat (idempotency).** Backend bir teslimatı yeniden denerken aynı ID'yi kullanır. İmzayı doğruladıktan sonra aşağıdaki PostgreSQL sorgusunu iş değişikliğiyle aynı transaction içinde çalıştırın. `webhook_receipts.delivery_id` alanı `text PRIMARY KEY` olmalıdır.

```sql
INSERT INTO webhook_receipts (delivery_id) VALUES ($1)
ON CONFLICT (delivery_id) DO NOTHING
RETURNING delivery_id;
```

Satır dönerse iş değişikliğini uygulayıp commit edin. Satır dönmezse teslimat daha önce işlenmiştir. Her iki durumda da başarılı işlemden sonra 2xx dönün. Geçici bir hata olursa rollback yapıp 5xx dönün ki aynı teslimat tekrar işlenebilsin.

```python
body = await req.body()
if not verify_webhook(body, req.headers, secret=secret):
    raise HTTPException(status_code=401)
delivery_id = req.headers["X-Geliver-Delivery-Id"]
event = WebhookUpdateTrackingRequest.model_validate_json(body)
```

[Webhook alıcısı örneği](examples/webhook_server.py)

Kayıtlı aboneliğe imzalı test göndermek için `client.test_webhook_by_id(webhook_id)` çağrısını kullanın. Yalnızca tür ve URL ile yapılan test imzasız gönderilir.

### Webhookları Yönetme

```python
client.create_webhook(url="https://yourapp.test/webhooks/geliver")
webhooks = client.list_webhooks()
```

---

## Testler

- Birim testleri için `httpx.MockTransport` kullanabilirsiniz; `tests` klasörüne bakın.
- Üretilmiş modeller `geliver.models` altında yer alır (OpenAPI'den otomatik üretilir).

### Manuel takip kontrolü (isteğe bağlı)

```python
s = client.get_shipment(shipment.id)
ts = getattr(s, 'trackingStatus', None)
print('Status:', ts.get('trackingStatusCode') if ts else None, ts.get('trackingSubStatusCode') if ts else None)
```

### Gönderi Listeleme, Getir, Güncelle, İptal, Klonla

- Listeleme (docs): https://docs.geliver.io/docs/shipments_and_transaction/get_all_shipments
- Gönderi getir (docs): https://docs.geliver.io/docs/shipments_and_transaction/get_shipment
- Paket güncelle (docs): https://docs.geliver.io/docs/shipments_and_transaction/update_package_shipment
- Gönderi iptal (docs): https://docs.geliver.io/docs/shipments_and_transaction/cancel_shipment
- Gönderi klonla (docs): https://docs.geliver.io/docs/shipments_and_transaction/clone_shipment

```python
# Listeleme (sayfalandırma)
resp = client.list_shipments({"page": 1, "limit": 20})
for shipment in resp.data or []:
    print(shipment.id, getattr(shipment, "statusCode", None))

# Getir
fetched = client.get_shipment("SHIPMENT_ID")
ts = getattr(fetched, "trackingStatus", {}) or {}
print("Tracking:", ts.get("trackingStatusCode"), ts.get("trackingSubStatusCode"))

# Paket güncelle (eni, boyu, yüksekliği ve ağırlığı string gönderin)
client.update_package(fetched.id, {
    "length": "12.0",
    "width": "12.0",
    "height": "10.0",
    "distanceUnit": "cm",
    "weight": "1.2",
    "massUnit": "kg",
})

# İptal
client.cancel_shipment(fetched.id)

# Klonla
cloned = client.clone_shipment(fetched.id)
print("Cloned shipment:", getattr(cloned, "id", None))
```

Listeleme parametreleri:
- Temel filtreler: `limit`, `page`, `sortBy`, `filter`, `startDate`, `endDate`, `statusFilter`
- Ek filtreler: `invoiceID`, `merchantCode`, `orderNumber`, `providerServiceCode`, `storeIdentifier`, `isReturned`
- `startDate` ve `endDate` ISO 8601 formatında gönderilir
- `statusFilter` değerleri: `CREATED`, `GOT_OFFERS`, `OFFER_ACCEPTED`, `TRACKING_CODE_CREATED`, `LABEL_PRINTED`, `SHIPPED`, `DELIVERED`, `CANCELED`, `RETURNED`, `RETURN_SHIPPED`, `FAILED`

---

## Modeller

- Shipment, Transaction, TrackingStatus, Address, ParcelTemplate, ProviderAccount, Webhook, Offer, PriceQuote ve daha fazlası.
- Tam liste için: `geliver.models` (otomatik oluşturulan modeller).

## Enum Kullanımı (TR)

```python
from geliver.models import ShipmentDistanceUnit, ShipmentMassUnit, ShipmentLabelFileType

shipment = client.create_shipment({
    "senderAddressID": sender["id"],
    "recipientAddressID": recipient["id"],
    "distanceUnit": ShipmentDistanceUnit.cm.value,
    "massUnit": ShipmentMassUnit.kg.value,
})
# Yanıtta label dosya türünü enum ile güvenli kontrol edebilirsiniz
if getattr(shipment, 'labelFileType', None) == ShipmentLabelFileType.PDF.value:
    print("PDF etiket hazır")
```

## Notlar ve İpuçları (TR)

- Ondalıklı alanlar (ör. length/weight) Decimal olarak işlenir; string kaynaklar hassasiyet kaybı olmadan Decimal'e dönüştürülür.
- Teklif üretimi zaman alabilir; 1 sn aralıklarla bekleme yeterlidir.
- Test gönderisi için `client.create_shipment_test(...)` veya `test=True` alanını kullanın; canlı ortamda `client.create_shipment(...)` çağırın.
- Takip numarası ile takip URL'si bazı kargo firmalarında teklif kabulünün hemen ardından oluşmayabilir. Paketi kargo şubesine teslim ettiğinizde veya kargo sizden teslim aldığında bu alanlar tamamlanır. Webhooklar ile değerleri otomatik çekebilir ya da teslimden sonra `shipment` GET isteği yaparak güncel bilgileri alabilirsiniz.
- Adres kuralları: phone alanı hem gönderici hem alıcı adresleri için zorunludur. Zip alanı gönderici adresi için zorunludur; alıcı adresi için opsiyoneldir. `create_sender_address` phone/zip eksikse, `create_recipient_address` phone eksikse hata verir.

## Örnekler

- Tam akış: `examples/full_flow.py`
- İade oluştur, etiketi sonra satın al: `examples/return_shipment.py`
- İade oluştur, etiketi hemen satın al: `examples/return_transaction.py`
- Tek aşamada gönderi (Create Transaction): `examples/onestep.py`
- Kapıda ödeme: `examples/pod.py`
- Kendi anlaşmanızla etiket satın alma: `examples/ownagreement.py`

İade örnekleri mevcut ve iade edilebilir bir shipment ID bekler. ID'yi `GELIVER_RETURN_SHIPMENT_ID` ile veya ilk komut satırı argümanı olarak verebilirsiniz.

---

## Hatalar ve İstisnalar

- İstemci şu durumlarda `GeliverError` fırlatır: (1) HTTP 4xx/5xx; (2) JSON envelope `result is False`.
- Hata alanları: `code: str|None`, `additional_message: str|None`, `status: int|None`, `response_body: Any`, `message`.

```python
from geliver.client import GeliverError

try:
    client.create_shipment({...})
except GeliverError as e:
    print('code:', e.code)
    print('message:', str(e))
    print('additional:', e.additional_message)
    print('status:', e.status)
```

- Şehir/İlçe seçimi: cityCode ve cityName beraber veya ayrı gönderilebilir; eşleşme açısından cityCode daha güvenilirdir. Şehir/ilçe verilerini API'den alabilirsiniz:

```python
cities = client.list_cities('TR')
districts = client.list_districts('TR', '34')
```

---

## Diğer Örnekler (Python)

- Sağlayıcı Hesapları (Provider Accounts)

```python
# Create provider account
acc = client.create_provider_account({
    'username': 'user', 'password': 'pass', 'name': 'My Account', 'providerCode': 'SURAT',
    'version': 1, 'isActive': True, 'isPublic': False, 'sharable': False, 'isDynamicPrice': False,
})
# List accounts
accounts = client.list_provider_accounts()
# Delete account
client.delete_provider_account(acc['id'], is_delete_account_connection=True)
```

- Kargo Şablonları (Parcel Templates)

```python
tpl = client.create_parcel_template({'name':'Small Box','distanceUnit':'cm','massUnit':'kg','height':'4','length':'4','weight':'1','width':'4'})
tpls = client.list_parcel_templates()
client.delete_parcel_template(tpl['id'])
```

[![Geliver Kargo Pazaryeri](https://geliver.io/geliverlogo.png)](https://geliver.io/)
Geliver Kargo Pazaryeri: https://geliver.io/

Etiketler (Tags): python, sdk, api-client, geliver, kargo, kargo-pazaryeri, shipping, e-commerce, turkey
