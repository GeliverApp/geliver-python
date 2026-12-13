# Changelog

Bu dosya SDK'daki önemli değişiklikleri listeler.

This file documents notable changes in the SDK.

## Sürüm / Version

- Türkçe: Bu değişiklikler `0.8.1` sürümü için hazırlandı.
- English: These changes are prepared for version `0.8.1`.

## Türkçe

### 0.8.1

- Bakiye sorgusu hem bakiye hem de borç tutarını döndürür.
- HTTP istemcisi yalnızca GET isteklerini otomatik tekrarlar.
- Gönderi ve işlem isteklerinde sipariş, kargo hesabı ve kapıda ödeme alanları korunur. Gönderi yanıtları artık SDK’dan içe aktarılan `Shipment` tipini kullanır ve `order.itemIDs` listesini okur.

### 0.8.0

- Liste yanıtları sayfalama bilgileriyle okunur. Gönderilerde takip durumu ve en ucuz teklif kimliği `shipment.trackingStatus.trackingStatusCode` ve `shipment.offers.cheapest.id` alanlarından okunabilir.

### 0.7.0

- Ham istek gövdesi, teslimat kimliği ve zaman damgasıyla HMAC-SHA256 webhook imzası doğrulanabilir. Kayıtlı webhook kimliğiyle imzalı test teslimatı gönderilebilir.
- Webhook doğrulaması artık varsayılan olarak açık. Alıcıyı güncellerken aboneliğin imza anahtarını doğrulama çağrısına verin.

### 0.6.0

- `get_current_organization()` API token’ına bağlı organizasyonun kimliğini ve varsa varsayılan gönderici adresinin kimliğini döndürür.

### 0.5.0

- Tüm yeni gönderilerde alıcı adresi zorunludur; gönderici adresi verilmezse kurumun varsayılan gönderici adresi kullanılır.
- `create_shipment(...)` ile `isReturn=True` ve gönderici/alıcı için bağımsız ID veya satır içi adres seçimi kullanılarak iade gönderisi oluşturulabilir.
- `examples/incoming_shipment.py` eklendi.

### 0.4.0

#### Eklendi

- `create_return_transaction(...)` ile iadeyi oluşturup etiketi hemen satın alma akışı eklendi.
- İki yeni iade örneği eklendi:
  - `examples/return_shipment.py`
  - `examples/return_transaction.py`

#### Değişti

- `create_return_shipment(...)` artık shipment-only iade akışıdır ve etiketi satın almaz.
- İade dokümanı iki akışı ayrı anlatır.
- README örnekleri, etiketin daha sonra `accept_offer(...)` ile satın alınabileceğini açıklar.

## English

### 0.8.1

- Organization balance requests return both balance and debt.
- Automatic retries apply only to GET requests.
- Shipment and transaction requests retain order, provider account and payment-on-delivery fields. Responses use the exported `Shipment` type and read `order.itemIDs` as a list.

### 0.8.0

- List methods decode rows and preserve pagination. Read shipment tracking and offers through model attributes such as `shipment.trackingStatus.trackingStatusCode` and `shipment.offers.cheapest.id`.

### 0.7.0

- Verify HMAC-SHA256 webhook signatures over the raw request body, delivery ID and timestamp. Send a signed test delivery using the registered webhook ID.
- Webhook verification is now enabled by default. When upgrading a receiver, pass the subscription signing secret to the verifier.

### 0.6.0

- `get_current_organization()` returns the organization ID for the API token and the default sender address ID, if configured.

### 0.5.0

- All new shipments require a recipient address; the organization default sender address is used when no sender is provided.
- `create_shipment(...)` supports independent returns with `isReturn=True`; the backend reverses the delivery direction for carriers.
- Added `examples/incoming_shipment.py`.

### 0.4.0

#### Added

- Added `create_return_transaction(...)` for creating a return shipment and purchasing the label immediately.
- Added return examples for:
  - `examples/return_shipment.py`
  - `examples/return_transaction.py`

#### Changed

- `create_return_shipment(...)` now represents the shipment-only return flow and does not purchase the label.
- Return documentation now explains the two return flows separately.
- README examples now document that label purchase can be performed later with `accept_offer(...)`.
