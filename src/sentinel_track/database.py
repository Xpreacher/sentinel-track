import os
import secrets
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

RAW_DB_URL = os.getenv("DATABASE_URL", "sqlite:///./sentinel_local.db")
if RAW_DB_URL.startswith("postgres://"): RAW_DB_URL = "postgresql+psycopg://" + RAW_DB_URL[len("postgres://"):]
elif RAW_DB_URL.startswith("postgresql://"): RAW_DB_URL = "postgresql+psycopg://" + RAW_DB_URL[len("postgresql://"):]

connect_args = {"check_same_thread": False} if RAW_DB_URL.startswith("sqlite") else {}
engine = create_engine(RAW_DB_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def utcnow():
    return datetime.now(timezone.utc)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    password_hash = Column(String(255), nullable=True)  # Nullable for Google OAuth users
    google_sub = Column(String(255), unique=True, nullable=True)
    emergency_contact = Column(String(32), nullable=True)
    totp_secret = Column(String(64), nullable=False)
    mfa_enabled = Column(Boolean, default=False)
    backup_codes_json = Column(Text, nullable=False)  # JSON list of hashed 1-time recovery codes
    created_at = Column(DateTime(timezone=True), default=utcnow)

    devices = relationship("Device", back_populates="owner", cascade="all, delete-orphan")

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    device_name = Column(String(255), nullable=False)
    imei = Column(String(32), unique=True, index=True, nullable=False)
    emergency_code = Column(String(6), unique=True, index=True, nullable=False)  # Unique 6-digit code
    device_token = Column(String(64), unique=True, index=True, default=lambda: secrets.token_hex(24))
    status = Column(String(32), default="SAFE")  # SAFE, STOLEN, RECOVERED
    baseline_sim = Column(String(255), nullable=True)
    current_sim = Column(String(255), nullable=True)
    sim_swapped = Column(Boolean, default=False)
    last_lat = Column(Float, nullable=True)
    last_lng = Column(Float, nullable=True)
    last_accuracy = Column(Float, nullable=True)
    battery_level = Column(Integer, nullable=True)
    network_type = Column(String(64), nullable=True)
    last_seen = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    owner = relationship("User", back_populates="devices")
    locations = relationship("LocationPing", back_populates="device", cascade="all, delete-orphan")

class LocationPing(Base):
    __tablename__ = "location_pings"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    accuracy = Column(Float, nullable=True)
    battery_level = Column(Integer, nullable=True)
    network_type = Column(String(64), nullable=True)
    sim_info = Column(String(255), nullable=True)
    source = Column(String(32), default="DIRECT")  # DIRECT, SMS_TRIGGER, BLUETOOTH_RELAY
    recorded_at = Column(DateTime(timezone=True), default=utcnow)

    device = relationship("Device", back_populates="locations")

def init_db():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

