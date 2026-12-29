"""Built-in web dashboard and JSON API server for SentinelTrack."""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .alerts import notify_stolen_checkin
from .store import (
    check_imei_public,
    get_device_by_code,
    record_checkin,
    register_device,
    set_device_status,
)

DEFAULT_DB = str(Path.home() / ".cache" / "sentinel-track" / "tracker.sqlite3")

DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SentinelTrack - Anti-Theft & IMEI Recovery</title>
<style>
  body { font-family: system-ui, sans-serif; background: #0f172a; color: #f1f5f9; margin: 0; padding: 1.5rem; }
  .wrap { max-width: 760px; margin: auto; }
  h1 { color: #38bdf8; margin-bottom: 0.25rem; }
  .sub { color: #94a3b8; margin-bottom: 1.5rem; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 1.25rem; margin-bottom: 1.25rem; }
  h2 { margin-top: 0; font-size: 1.15rem; color: #38bdf8; }
  label { display: block; font-size: 0.85rem; color: #cbd5e1; margin-top: 0.75rem; }
  input { width: 100%; box-sizing: border-box; padding: 0.65rem; margin-top: 0.25rem; border-radius: 6px; border: 1px solid #475569; background: #0f172a; color: #fff; font-size: 1rem; }
  button { margin-top: 1rem; padding: 0.7rem 1.2rem; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; font-size: 0.95rem; }
  .btn-primary { background: #0284c7; color: #fff; }
  .btn-danger { background: #dc2626; color: #fff; }
  .btn-safe { background: #16a34a; color: #fff; }
  .result { margin-top: 1rem; padding: 0.9rem; border-radius: 6px; background: #0f172a; border: 1px solid #334155; display: none; }
  .badge { padding: 0.2rem 0.55rem; border-radius: 4px; font-weight: bold; font-size: 0.8rem; }
  .SAFE, .RECOVERED, .ACTIVE { background: #16a34a; color: #fff; } .STOLEN { background: #dc2626; color: #fff; }
  .STOLEN { background: #dc2626; color: #fff; }
  .SAFE, .RECOVERED { background: #16a34a; color: #fff; }
  .UNREGISTERED { background: #475569; color: #fff; }
  a { color: #38bdf8; }
  table { width: 100%; border-collapse: collapse; margin-top: 0.75rem; font-size: 0.9rem; }
  th, td { text-align: left; padding: 0.5rem; border-bottom: 1px solid #334155; }
</style>
</head>
<body>
<div class="wrap">
  <h1>SentinelTrack</h1>
  <div class="sub">Free, No-Email Anti-Theft Phone Recovery & Stolen-IMEI Checker</div>
  <div class="card">
    <h2>1. Track a Missing Phone (6-Digit Recovery Code)</h2>
    <label>Enter Your 6-Digit Recovery Code</label>
    <input id="trackCode" placeholder="e.g. 482910" maxlength="6">
    <button class="btn-primary" onclick="trackDevice()">Locate Phone</button>
    <div id="trackOut" class="result"></div>
  </div>
  <div class="card">
    <h2>2. Check Second-Hand Phone IMEI Before Buying</h2>
    <label>15-Digit IMEI Number (Dial *#06# on the phone)</label>
    <input id="imeiLookup" placeholder="e.g. 356938035643809" maxlength="15">
    <button class="btn-primary" onclick="checkImei()">Verify IMEI Status</button>
    <div id="imeiOut" class="result"></div>
  </div>
  <div class="card">
    <h2>3. Protect a Phone Before Theft (Get Your 6-Digit Code)</h2>
    <label>Your Name / Nickname</label>
    <input id="regOwner" placeholder="e.g. Chinedu">
    <label>Phone Brand & Model</label>
    <input id="regModel" placeholder="e.g. Redmi Note 13 / Samsung A15">
    <label>15-Digit IMEI (Dial *#06#)</label>
    <input id="regImei" placeholder="15 digits" maxlength="15">
    <label>Trusted Friend / Family Phone Number</label>
    <input id="regContact" placeholder="e.g. 0803 000 0000">
    <label>Optional Telegram Chat ID (for instant stolen-phone map alerts)</label>
    <input id="regTelegram" placeholder="e.g. 123456789 (get from @userinfobot)">
    <button class="btn-primary" onclick="registerPhone()">Generate Recovery Code</button>
    <div id="regOut" class="result"></div>
  </div>
</div>
<script>
async function api(url, method="GET", body=null) {
  const opts = { method, headers: { "Content-Type": "application/json" } };
  if (body) opts.body = JSON.stringify(body);
  const res = await fetch(url, opts);
  return await res.json();
}
async function registerPhone() {
  const out = document.getElementById("regOut");
  out.style.display = "block";
  const data = await api("/api/register", "POST", {
    owner_name: document.getElementById("regOwner").value,
    device_model: document.getElementById("regModel").value,
    imei: document.getElementById("regImei").value,
    emergency_contact: document.getElementById("regContact").value,
    telegram_chat_id: document.getElementById("regTelegram").value
  });
  if (data.error) { out.innerHTML = `<span style="color:#f87171">${data.error}</span>`; return; }
  out.innerHTML = `<strong style="color:#4ade80">Device Protected! Save these codes:</strong><br><br><strong>6-Digit Recovery Code:</strong> <span style="font-size:1.3rem;color:#38bdf8">${data.recovery_code}</span><br><strong>Android App Token:</strong> <code>${data.device_token}</code>`;
}
async function trackDevice() {
  const code = document.getElementById("trackCode").value.trim();
  const out = document.getElementById("trackOut");
  out.style.display = "block";
  const data = await api(`/api/track?code=${encodeURIComponent(code)}`);
  if (data.error) { out.innerHTML = `<span style="color:#f87171">${data.error}</span>`; return; }
  let rows = data.checkins.map(c => `<tr><td>${c.recorded_at.replace("T"," ").slice(0,19)} UTC</td><td><a href="${c.maps_url}" target="_blank">Open Google Maps (${c.latitude.toFixed(5)}, ${c.longitude.toFixed(5)})</a></td><td>${c.battery_pct ?? "-"}%</td><td>${c.network_info || "-"}</td></tr>`).join("");
  if (!rows) rows = `<tr><td colspan="4">No GPS check-ins yet. Once the phone connects to internet, its location appears here!</td></tr>`;
  out.innerHTML = `<strong>${data.device_model}</strong> (Owner: ${data.owner_name}) - <span class="badge ${data.status}">${data.status}</span><br><small>IMEI: ${data.imei} | Emergency Contact: ${data.emergency_contact}</small><br><button class="btn-danger" onclick="updateStatus('${data.recovery_code}','STOLEN')">Mark as STOLEN</button> <button class="btn-safe" onclick="updateStatus('${data.recovery_code}','RECOVERED')">Mark as RECOVERED</button><table><thead><tr><th>Time</th><th>Location</th><th>Battery</th><th>Network</th></tr></thead><tbody>${rows}</tbody></table>`;
}
async function updateStatus(code, status) {
  await api("/api/status", "POST", { recovery_code: code, status });
  trackDevice();
}
async function checkImei() {
  const imei = document.getElementById("imeiLookup").value.trim();
  const out = document.getElementById("imeiOut");
  out.style.display = "block";
  const data = await api(`/api/imei?imei=${encodeURIComponent(imei)}`);
  if (data.error) { out.innerHTML = `<span style="color:#f87171">${data.error}</span>`; return; }
  if (!data.registered) { out.innerHTML = `<span class="badge UNREGISTERED">NOT REPORTED</span> This IMEI is not in the SentinelTrack registry.`; return; }
  const warn = data.status === "STOLEN" ? `<br><strong style="color:#f87171">WARNING: Reported STOLEN! Contact owner at: ${data.emergency_contact}</strong>` : "";
  const pubStatus = data.status === "STOLEN" ? "STOLEN" : "SAFE"; out.innerHTML = `<strong>${data.device_model}</strong> - Status: <span class="badge ${pubStatus}">${pubStatus}</span>${warn}`;
}
</script>
</body>
</html>"""

def make_handler(db_path: str):
    class TrackerHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            raw = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _read_json(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8") if length else "{}"
            return json.loads(body)

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            try:
                if parsed.path == "/":
                    raw = DASHBOARD_HTML.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                elif parsed.path == "/api/track":
                    code = (qs.get("code") or [""])[0]
                    device = get_device_by_code(db_path, code)
                    if not device:
                        self._send_json(404, {"error": "No device found with that 6-digit code."})
                    else:
                        self._send_json(200, device)
                elif parsed.path == "/api/imei":
                    imei = (qs.get("imei") or [""])[0]
                    self._send_json(200, check_imei_public(db_path, imei))
                else:
                    self._send_json(404, {"error": "Not found"})
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            try:
                data = self._read_json()
                if parsed.path == "/api/register":
                    result = register_device(
                        db_path,
                        data.get("owner_name", ""),
                        data.get("device_model", ""),
                        data.get("imei", ""),
                        data.get("emergency_contact", ""),
                        data.get("telegram_chat_id", ""),
                    )
                    self._send_json(201, result)
                elif parsed.path == "/api/checkin":
                    result = record_checkin(
                        db_path,
                        data.get("device_token", ""),
                        float(data["latitude"]),
                        float(data["longitude"]),
                        int(data["battery_pct"]) if data.get("battery_pct") is not None else None,
                        str(data.get("network_info", "")),
                        self.client_address[0],
                    )
                    result["alert_sent"] = notify_stolen_checkin(result, result)
                    self._send_json(200, result)
                elif parsed.path == "/api/status":
                    updated = set_device_status(
                        db_path,
                        data.get("recovery_code", ""),
                        data.get("status", ""),
                    )
                    if not updated:
                        self._send_json(404, {"error": "Invalid 6-digit recovery code."})
                    else:
                        self._send_json(200, {"ok": True})
                else:
                    self._send_json(404, {"error": "Not found"})
            except (ValueError, KeyError, TypeError) as exc:
                self._send_json(400, {"error": str(exc)})
            except PermissionError as exc:
                self._send_json(403, {"error": str(exc)})

        def log_message(self, format: str, *args: Any) -> None:
            return

    return TrackerHandler


def main() -> int:
    parser = argparse.ArgumentParser(prog="sentinel-track", description="SentinelTrack Anti-Theft Recovery Server")
    parser.add_argument("--host", default="127.0.0.1", help="bind host (use 0.0.0.0 for LAN/phone access)")
    parser.add_argument("--port", type=int, default=8090, help="server port (default 8090)")
    parser.add_argument("--db", default=DEFAULT_DB, help="SQLite database path")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), make_handler(args.db))
    print(f"SentinelTrack dashboard running at http://{args.host}:{args.port} (Press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down SentinelTrack.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

