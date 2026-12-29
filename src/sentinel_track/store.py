"""SQLite storage and recovery logic for SentinelTrack."""

from __future__ import annotations

import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

IMEI_PATTERN = re.compile(r"^\d{15}$")


def init_db(db_path: str) -> None:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recovery_code TEXT UNIQUE NOT NULL,
                device_token TEXT UNIQUE NOT NULL,
                owner_name TEXT NOT NULL,
                device_model TEXT NOT NULL,
                imei TEXT UNIQUE NOT NULL,
                emergency_contact TEXT NOT NULL,
                telegram_chat_id TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'SAFE',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id INTEGER NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                battery_pct INTEGER,
                network_info TEXT,
                ip_address TEXT,
                recorded_at TEXT NOT NULL,
                FOREIGN KEY(device_id) REFERENCES devices(id)
            )
            """
        )
        conn.commit()


def _generate_code(conn: sqlite3.Connection) -> str:
    for _ in range(50):
        code = f"{secrets.randbelow(900000) + 100000}"
        row = conn.execute("SELECT 1 FROM devices WHERE recovery_code = ?", (code,)).fetchone()
        if not row:
            return code
    raise RuntimeError("Could not allocate unique 6-digit recovery code.")


def register_device(
    db_path: str,
    owner_name: str,
    device_model: str,
    imei: str,
    emergency_contact: str,
    telegram_chat_id: str = "",
) -> dict[str, str]:
    clean_imei = imei.strip()
    if not IMEI_PATTERN.match(clean_imei):
        raise ValueError("IMEI must be exactly 15 digits (dial *#06# on the phone to see it).")
    if not owner_name.strip() or not device_model.strip():
        raise ValueError("Owner name and device model are required.")

    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        existing = conn.execute("SELECT 1 FROM devices WHERE imei = ?", (clean_imei,)).fetchone()
        if existing:
            raise ValueError("This 15-digit IMEI is already registered.")
        recovery_code = _generate_code(conn)
        device_token = secrets.token_hex(16)
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT INTO devices (recovery_code, device_token, owner_name, device_model, imei, emergency_contact, telegram_chat_id, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'SAFE', ?)
            """,
            (
                recovery_code,
                device_token,
                owner_name.strip(),
                device_model.strip(),
                clean_imei,
                emergency_contact.strip(),
                telegram_chat_id.strip(),
                now,
            ),
        )
        conn.commit()
    return {
        "recovery_code": recovery_code,
        "device_token": device_token,
        "imei": clean_imei,
        "device_model": device_model.strip(),
    }


def record_checkin(
    db_path: str,
    device_token: str,
    latitude: float,
    longitude: float,
    battery_pct: int | None = None,
    network_info: str = "",
    ip_address: str = "",
) -> dict[str, Any]:
    if not (-90.0 <= latitude <= 90.0 and -180.0 <= longitude <= 180.0):
        raise ValueError("Invalid GPS coordinates.")
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        device = conn.execute(
            "SELECT id, status, device_model, owner_name, imei, telegram_chat_id FROM devices WHERE device_token = ?",
            (device_token.strip(),),
        ).fetchone()
        if not device:
            raise PermissionError("Unknown device token.")
        now = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT INTO checkins (device_id, latitude, longitude, battery_pct, network_info, ip_address, recorded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (device["id"], latitude, longitude, battery_pct, network_info.strip(), ip_address, now),
        )
        conn.commit()
        return {
            "ok": True,
            "status": device["status"],
            "device_model": device["device_model"],
            "owner_name": device["owner_name"],
            "imei": device["imei"],
            "telegram_chat_id": device["telegram_chat_id"],
            "latitude": latitude,
            "longitude": longitude,
            "battery_pct": battery_pct,
            "network_info": network_info.strip(),
            "recorded_at": now,
        }


def get_device_by_code(db_path: str, recovery_code: str) -> dict[str, Any] | None:
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        device = conn.execute(
            "SELECT * FROM devices WHERE recovery_code = ?",
            (recovery_code.strip(),),
        ).fetchone()
        if not device:
            return None
        rows = conn.execute(
            """
            SELECT latitude, longitude, battery_pct, network_info, ip_address, recorded_at
            FROM checkins WHERE device_id = ? ORDER BY id DESC LIMIT 25
            """,
            (device["id"],),
        ).fetchall()
        history = [
            {
                **dict(r),
                "maps_url": f"https://google.com{r['latitude']},{r['longitude']}",
            }
            for r in rows
        ]
        return {
            "recovery_code": device["recovery_code"],
            "owner_name": device["owner_name"],
            "device_model": device["device_model"],
            "imei": device["imei"],
            "emergency_contact": device["emergency_contact"],
            "status": device["status"],
            "created_at": device["created_at"],
            "checkins": history,
        }


def set_device_status(db_path: str, recovery_code: str, status: str) -> bool:
    clean_status = status.strip().upper()
    if clean_status not in {"SAFE", "STOLEN", "RECOVERED"}:
        raise ValueError("Status must be SAFE, STOLEN, or RECOVERED.")
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        cur = conn.execute(
            "UPDATE devices SET status = ? WHERE recovery_code = ?",
            (clean_status, recovery_code.strip()),
        )
        conn.commit()
        return cur.rowcount > 0


def check_imei_public(db_path: str, imei: str) -> dict[str, Any]:
    clean_imei = imei.strip()
    if not IMEI_PATTERN.match(clean_imei):
        raise ValueError("Please enter a valid 15-digit IMEI number.")
    init_db(db_path)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.row_factory = sqlite3.Row
        device = conn.execute(
            "SELECT device_model, status, emergency_contact FROM devices WHERE imei = ?",
            (clean_imei,),
        ).fetchone()
        if not device:
            return {"imei": clean_imei, "registered": False, "status": "UNREGISTERED"}
        return {
            "imei": clean_imei,
            "registered": True,
            "device_model": device["device_model"],
            "status": device["status"],
            "emergency_contact": device["emergency_contact"] if device["status"] == "STOLEN" else None,
        }

