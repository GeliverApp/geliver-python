from __future__ import annotations

import hashlib
import hmac
import re
import time
from typing import Mapping, Optional


def verify_webhook(body: bytes, headers: Mapping[str, str], *, enable_verification: bool = True, secret: Optional[str] = None) -> bool:
    """Authenticate the raw request body with the webhook's signing secret."""
    if not enable_verification:
        return True
    if not secret:
        return False

    values = {}
    for name, value in headers.items():
        key = name.lower()
        if key in ("x-geliver-timestamp", "x-geliver-delivery-id", "x-geliver-signature"):
            if key in values:
                return False
            values[key] = value
    timestamp = values.get("x-geliver-timestamp", "")
    delivery_id = values.get("x-geliver-delivery-id", "")
    signature = values.get("x-geliver-signature", "")
    if not delivery_id or not re.fullmatch(r"[+-]?[0-9]+", timestamp):
        return False
    try:
        seconds = int(timestamp)
    except ValueError:
        return False
    if abs(seconds - int(time.time())) > 300 or not re.fullmatch(r"v1=[0-9a-fA-F]{64}", signature):
        return False

    mac = hmac.new(secret.encode("utf-8"), f"{timestamp}.{delivery_id}.".encode("utf-8"), hashlib.sha256)
    mac.update(body)
    return hmac.compare_digest(mac.digest(), bytes.fromhex(signature[3:]))
