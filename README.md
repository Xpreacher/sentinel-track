# SentinelTrack

**Free, No-Email Anti-Theft Phone Recovery Dashboard, Stolen-IMEI Checker & Android Client**

SentinelTrack is an open-source anti-theft recovery toolkit designed so everyday phone owners do not lose access to their devices because of forgotten email passwords or expensive tracking fees.

## Key Features
1. **No-Email 6-Digit Recovery Code:** Register your phone's 15-digit IMEI (`*#06#`) and trusted emergency contact to receive a simple 6-digit recovery PIN and Android app token.
2. **Android Boot & SMS Recovery Client (`android-client/`):** Automatically reports GPS coordinates, battery level, and network info on reboot (`BOOT_COMPLETED`) and responds to offline SMS triggers (`LOCATE <6-digit-code>`) with a Google Maps link.
3. **Public Second-Hand IMEI Checker:** Allows buyers to verify whether a 15-digit IMEI has been reported `STOLEN` before purchasing a used phone.
4. **Zero External Python Dependencies:** Built using only the Python 3.10+ standard library (`http.server`, `sqlite3`, `json`, `secrets`).

## Quick Start (Server & Web Dashboard)

```sh
git clone https://https://github.comXpreacher/sentinel-track.git
cd sentinel-track
python -m pip install .
sentinel-track --host 0.0.0.0 --port 8090
```

Open `http://localhost:8090` in your browser to register a phone, track a missing device, or check an IMEI.

## Running Automated Tests

```powershell
$env:PYTHONPATH="src"; python -m unittest discover -s tests -v
```

