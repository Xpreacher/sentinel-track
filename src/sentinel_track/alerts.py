import os
import logging
import httpx

logger = logging.getLogger("sentinel_alerts")
TERMII_API_KEY = os.getenv("TERMII_API_KEY", "")
TERMII_SENDER_ID = os.getenv("TERMII_SENDER_ID", "Sentinel")
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")

async def send_server_alert(to_phone: str | None, to_email: str | None, subject: str, message: str):
    """Sends SMS (via Termii Nigeria) and Email (via Resend) from the server so the stolen phone needs 0 airtime."""
    if TERMII_API_KEY and to_phone:
        formatted_phone = to_phone.strip()
        if formatted_phone.startswith("0") and len(formatted_phone) == 11:
            formatted_phone = "234" + formatted_phone[1:]
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                await client.post("https://https://termii.com", json={
                    "to": formatted_phone,
                    "from": TERMII_SENDER_ID,
                    "sms": message[:160],
                    "type": "plain",
                    "channel": "generic",
                    "api_key": TERMII_API_KEY
                })
        except Exception as e:
            logger.warning(f"Termii SMS alert failed: {e}")

    if RESEND_API_KEY and to_email:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                await client.post(
                    "https://https://resend.com",
                    headers={"Authorization": f"Bearer {RESEND_API_KEY}"},
                    json={
                        "from": "Losfon Alerts <onboarding@resend.dev>",
                        "to": [to_email],
                        "subject": subject,
                        "text": message
                    }
                )
        except Exception as e:
            logger.warning(f"Email alert failed: {e}")

    logger.info(f"[ALERT QUEUED] To={to_phone or to_email} | {subject}: {message}")

