"""Instant Telegram Bot alerts when a stolen device checks in."""

from __future__ import annotations

import json
import os
import urllib.request
from typing import Any

def send_telegram_alert(chat_id: str, message: str, bot_token: str | None = None) -> bool:
    token = (bot_token or os.environ.get("SENTINEL_TELEGRAM_BOT_TOKEN", "")).strip()
    target_chat = chat_id.strip()
    if not token or not target_chat:
        return False
    url = f"https://telegram.org{token}/sendMessage"
    payload = json.dumps({"chat_id": target_chat, "text": message}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status == 200
    except Exception:
        return False

def notify_stolen_checkin(device: dict[str, Any], checkin: dict[str, Any]) -> bool:
    chat_id = str(device.get("telegram_chat_id") or "").strip()
    if not chat_id or device.get("status") != "STOLEN":
        return False
    maps_url = f"https://google.com{checkin['latitude']},{checkin['longitude']}"
    msg = (
        f"?? SENTINELTRACK STOLEN DEVICE ALERT!\n"
        f"Device: {device.get('device_model')} (Owner: {device.get('owner_name')})\n"
        f"IMEI: {device.get('imei')}\n"
        f"Battery: {checkin.get('battery_pct')}% | Network: {checkin.get('network_info') or 'Unknown'}\n"
        f"Live Location: {maps_url}"
    )
    return send_telegram_alert(chat_id, msg)
