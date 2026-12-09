# Run with FastAPI and Uvicorn installed: uvicorn webhook_server:app
import os

from fastapi import FastAPI, HTTPException, Request
from geliver import verify_webhook, WebhookUpdateTrackingRequest

app = FastAPI()
secret = os.environ["GELIVER_WEBHOOK_SECRET"]

@app.post("/webhooks/geliver")
async def webhook(req: Request):
    # Verify the signed bytes before decoding JSON.
    body = await req.body()
    if not verify_webhook(body, req.headers, secret=secret):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    delivery_id = req.headers["X-Geliver-Delivery-Id"]
    # Insert delivery_id under a unique key and apply the update in one DB transaction.
    # A committed duplicate gets 2xx. Roll back transient failures and return 5xx.
    evt = WebhookUpdateTrackingRequest.model_validate_json(body)
    if evt.event == "TRACK_UPDATED":
        shipment = evt.data
        print("Tracking update:", delivery_id, shipment.trackingUrl, shipment.trackingNumber)
    return {"status": "ok"}
