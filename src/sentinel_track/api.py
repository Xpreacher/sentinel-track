import time
import pyotp
from collections import defaultdict
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException, Request, BackgroundTasks
from fastapi.responses import HTMLResponse
from pathlib import Path
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from .web_portal import PORTAL_HTML
from .web_portal import PORTAL_HTML
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from .database import init_db, get_db, User, Device, LocationPing
from .auth import (
    hash_secret, verify_secret, generate_mfa_and_backups,
    verify_mfa_or_backup, create_access_token, get_current_user,
    validate_emergency_code_format
)
from .alerts import send_server_alert

app = FastAPI(title="Losfon Cloud API", version="2.0.0")
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

PIN_ATTEMPTS: dict[str, list[float]] = defaultdict(list)

def check_rate_limit(ip: str):
    now = time.time()
    PIN_ATTEMPTS[ip] = [t for t in PIN_ATTEMPTS[ip] if now - t < 900]
    if len(PIN_ATTEMPTS[ip]) >= 5:
        raise HTTPException(status_code=429, detail="Too many attempts. Locked for 15 minutes.")
    PIN_ATTEMPTS[ip].append(now)

class RegisterUserReq(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    emergency_contact: Optional[str] = None

class LoginReq(BaseModel):
    email: EmailStr
    password: str
    mfa_code: Optional[str] = None

class RegisterDeviceReq(BaseModel):
    device_name: str
    imei: str
    emergency_code: str

class ResetCodeReq(BaseModel):
    new_emergency_code: str
    mfa_or_backup_code: str

class TelemetryReq(BaseModel):
    device_token: str
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    battery_level: Optional[int] = None
    network_type: Optional[str] = None
    sim_info: Optional[str] = None
    source: str = "DIRECT"

@app.get("/", response_class=HTMLResponse)
def root():
    return PORTAL_HTML

@app.post("/api/auth/register")
def register_user(req: RegisterUserReq, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email.lower()).first():
        raise HTTPException(status_code=400, detail="Email is already registered.")
    totp_secret, plain_backups, hashed_backups = generate_mfa_and_backups()
    user = User(
        email=req.email.lower(),
        full_name=req.full_name.strip(),
        password_hash=hash_secret(req.password),
        emergency_contact=req.emergency_contact,
        totp_secret=totp_secret,
        mfa_enabled=False,
        backup_codes_json=hashed_backups
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    otpauth_uri = pyotp.TOTP(totp_secret).provisioning_uri(name=user.email, issuer_name="Losfon")
    return {
        "access_token": create_access_token(user.id, user.email),
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name},
        "mfa_setup": {"secret": totp_secret, "otpauth_uri": otpauth_uri},
        "backup_recovery_codes": plain_backups
    }

@app.post("/api/auth/login")
def login_user(req: LoginReq, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.lower()).first()
    if not user or not user.password_hash or not verify_secret(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    if user.mfa_enabled:
        if not req.mfa_code or not verify_mfa_or_backup(user, req.mfa_code, db):
            raise HTTPException(status_code=403, detail="MFA_REQUIRED")
    return {
        "access_token": create_access_token(user.id, user.email),
        "user": {"id": user.id, "email": user.email, "full_name": user.full_name, "mfa_enabled": user.mfa_enabled}
    }

@app.post("/api/auth/mfa/enable")
def enable_mfa(code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_mfa_or_backup(user, code, db):
        raise HTTPException(status_code=400, detail="Invalid authenticator code.")
    user.mfa_enabled = True
    db.commit()
    return {"status": "MFA enabled"}

@app.get("/api/codes/check/{code}")
def check_code_availability(code: str, db: Session = Depends(get_db)):
    validate_emergency_code_format(code)
    exists = db.query(Device).filter(Device.emergency_code == code).first() is not None
    return {"code": code, "available": not exists}

@app.post("/api/devices/register")
def register_device(req: RegisterDeviceReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    validate_emergency_code_format(req.emergency_code)
    clean_imei = req.imei.strip()
    if db.query(Device).filter(Device.imei == clean_imei).first():
        raise HTTPException(status_code=400, detail="This IMEI is already registered.")
    if db.query(Device).filter(Device.emergency_code == req.emergency_code).first():
        raise HTTPException(status_code=409, detail="That 6-digit code is already taken. Please choose another.")

    dev = Device(
        user_id=user.id,
        device_name=req.device_name.strip(),
        imei=clean_imei,
        emergency_code=req.emergency_code,
        status="SAFE"
    )
    db.add(dev)
    db.commit()
    db.refresh(dev)
    return {
        "id": dev.id,
        "device_name": dev.device_name,
        "imei": dev.imei,
        "emergency_code": dev.emergency_code,
        "device_token": dev.device_token,
        "status": dev.status
    }

@app.get("/api/devices/mine")
def list_my_devices(user: User = Depends(get_current_user)):
    return [
        {
            "id": d.id,
            "device_name": d.device_name,
            "imei": d.imei,
            "emergency_code": d.emergency_code,
            "device_token": d.device_token,
            "status": d.status,
            "sim_swapped": d.sim_swapped,
            "last_lat": d.last_lat,
            "last_lng": d.last_lng,
            "battery_level": d.battery_level,
            "last_seen": d.last_seen
        }
        for d in user.devices
    ]

@app.post("/api/devices/{device_id}/reset-code")
def reset_emergency_code(device_id: int, req: ResetCodeReq, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not verify_mfa_or_backup(user, req.mfa_or_backup_code, db):
        raise HTTPException(status_code=403, detail="Invalid MFA or Backup Recovery Code.")
    validate_emergency_code_format(req.new_emergency_code)
    if db.query(Device).filter(Device.emergency_code == req.new_emergency_code).first():
        raise HTTPException(status_code=409, detail="That 6-digit code is already taken.")
    dev = db.query(Device).filter(Device.id == device_id, Device.user_id == user.id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found.")
    dev.emergency_code = req.new_emergency_code
    db.commit()
    return {"status": "updated", "emergency_code": dev.emergency_code}

@app.get("/api/track/{emergency_code}")
def emergency_track(emergency_code: str, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    dev = db.query(Device).filter(Device.emergency_code == emergency_code.strip()).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Invalid 6-digit emergency code.")
    PIN_ATTEMPTS.pop(client_ip, None)
    maps_url = f"https://www.google.com/maps?q={dev.last_lat},{dev.last_lng}" if dev.last_lat and dev.last_lng else None
    return {
        "device_name": dev.device_name,
        "imei": dev.imei,
        "status": dev.status,
        "sim_swapped": dev.sim_swapped,
        "current_sim": dev.current_sim,
        "last_lat": dev.last_lat,
        "last_lng": dev.last_lng,
        "battery_level": dev.battery_level,
        "network_type": dev.network_type,
        "last_seen": dev.last_seen,
        "maps_url": maps_url
    }

@app.post("/api/track/{emergency_code}/stolen")
def mark_device_stolen(emergency_code: str, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(client_ip)
    dev = db.query(Device).filter(Device.emergency_code == emergency_code.strip()).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Invalid 6-digit emergency code.")
    PIN_ATTEMPTS.pop(client_ip, None)
    dev.status = "STOLEN"
    db.commit()
    return {"status": "STOLEN", "message": f"{dev.device_name} is now flagged as STOLEN."}

@app.post("/api/devices/{device_id}/recover")
def mark_device_recovered(device_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    dev = db.query(Device).filter(Device.id == device_id, Device.user_id == user.id).first()
    if not dev:
        raise HTTPException(status_code=404, detail="Device not found.")
    dev.status = "SAFE"
    dev.sim_swapped = False
    db.commit()
    return {"status": "SAFE"}

@app.get("/api/imei/{imei}")
def public_imei_check(imei: str, db: Session = Depends(get_db)):
    clean = imei.strip()
    dev = db.query(Device).filter(Device.imei == clean).first()
    if not dev:
        return {"registered": False, "imei": clean, "display_status": "UNREGISTERED"}
    display_status = "STOLEN" if dev.status == "STOLEN" else "SAFE"
    return {
        "registered": True,
        "imei": dev.imei,
        "device_name": dev.device_name,
        "display_status": display_status,
        "warning": "DO NOT BUY - Reported STOLEN by owner." if display_status == "STOLEN" else None
    }

@app.post("/api/telemetry/ping")
async def ingest_telemetry(req: TelemetryReq, bg: BackgroundTasks, db: Session = Depends(get_db)):
    dev = db.query(Device).filter(Device.device_token == req.device_token).first()
    if not dev:
        raise HTTPException(status_code=401, detail="Invalid device token.")

    now = datetime.now(timezone.utc)
    sim_changed = False
    if req.sim_info and req.sim_info not in ("NO_SIM", "NO_PERM"):
        if not dev.baseline_sim:
            dev.baseline_sim = req.sim_info
        elif dev.baseline_sim != req.sim_info and dev.current_sim != req.sim_info:
            sim_changed = True
            dev.sim_swapped = True
        dev.current_sim = req.sim_info

    dev.last_lat = req.latitude
    dev.last_lng = req.longitude
    dev.last_accuracy = req.accuracy
    dev.battery_level = req.battery_level
    dev.network_type = req.network_type
    dev.last_seen = now

    ping = LocationPing(
        device_id=dev.id,
        latitude=req.latitude,
        longitude=req.longitude,
        accuracy=req.accuracy,
        battery_level=req.battery_level,
        network_type=req.network_type,
        sim_info=req.sim_info,
        source=req.source
    )
    db.add(ping)
    db.commit()

    maps_url = f"https://www.google.com/maps?q={req.latitude},{req.longitude}"
    owner = dev.owner
    if sim_changed:
        alert_msg = f"Losfon ALERT: SIM changed on {dev.device_name} ({req.sim_info}). Location: {maps_url}"
        bg.add_task(send_server_alert, owner.emergency_contact, owner.email, "SIM Swap Detected!", alert_msg)
    elif dev.status == "STOLEN":
        alert_msg = f"Losfon: Stolen {dev.device_name} spotted ({req.source}). Map: {maps_url}"
        bg.add_task(send_server_alert, owner.emergency_contact, owner.email, "Stolen Phone Location Update", alert_msg)

    return {"ok": True, "status": dev.status, "sim_swapped": dev.sim_swapped}
