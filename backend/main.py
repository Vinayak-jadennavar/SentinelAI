
from datetime import datetime
from pathlib import Path
import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/sentinelai"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False)
    log_message = Column(Text, nullable=False)
    incident_type = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False)


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SentinelAI",
    description="AI-Powered IT Incident Detection Dashboard",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


SAMPLE_INCIDENTS = [
    {
        "timestamp": datetime(2026, 8, 23, 10, 2, 20),
        "log_message": "2026-08-23 10:02:20 WARNING CPU usage is 85%",
        "incident_type": "SYSTEM",
        "severity": "MEDIUM",
    },
    {
        "timestamp": datetime(2026, 8, 23, 10, 3, 10),
        "log_message": "2026-08-23 10:03:10 ERROR Database connection failed",
        "incident_type": "DATABASE",
        "severity": "HIGH",
    },
    {
        "timestamp": datetime(2026, 8, 23, 10, 3, 12),
        "log_message": "2026-08-23 10:03:12 ERROR Database connection timeout",
        "incident_type": "DATABASE",
        "severity": "HIGH",
    },
    {
        "timestamp": datetime(2026, 8, 23, 10, 5, 22),
        "log_message": "2026-08-23 10:05:22 WARNING Memory usage is 80%",
        "incident_type": "SYSTEM",
        "severity": "MEDIUM",
    },
    {
        "timestamp": datetime(2026, 8, 23, 10, 6, 30),
        "log_message": "2026-08-23 10:06:30 ERROR Database connection failed",
        "incident_type": "DATABASE",
        "severity": "HIGH",
    },
]


def seed_database():
    db = SessionLocal()
    try:
        if db.query(Incident).count() == 0:
            for item in SAMPLE_INCIDENTS:
                db.add(Incident(**item))
            db.commit()
    finally:
        db.close()


seed_database()


def incident_to_dict(incident: Incident):
    return {
        "id": incident.id,
        "timestamp": incident.timestamp.isoformat(),
        "log_message": incident.log_message,
        "type": incident.incident_type,
        "severity": incident.severity,
    }


def get_ai_analysis(incident: Incident):
    log = incident.log_message.lower()

    if "database connection timeout" in log:
        return (
            "The database connection timed out. The database may be slow, "
            "unavailable, or experiencing network connectivity problems."
        )

    if "database connection failed" in log:
        return (
            "A database connection failure was detected. The PostgreSQL service, "
            "credentials, connection settings, or database availability should be checked."
        )

    if "cpu" in log and "85" in log:
        return (
            "CPU utilization is high. A running process may be consuming excessive "
            "CPU resources and should be investigated."
        )

    if "memory" in log and "80" in log:
        return (
            "Memory utilization is elevated. Check memory-consuming processes and "
            "monitor the system for continued growth."
        )

    if "error" in log:
        return "An error condition has been detected in the system logs. Further investigation is recommended."

    if "warning" in log:
        return "A warning condition has been detected. The system should be monitored for further abnormal activity."

    return "The log contains an abnormal event that requires further investigation."


def get_possible_cause(incident: Incident):
    log = incident.log_message.lower()

    if "database connection failed" in log:
        return (
            "The PostgreSQL service may be unavailable, the database connection "
            "settings may be incorrect, or the server may be overloaded."
        )

    if "database connection timeout" in log:
        return (
            "The database server may be overloaded, unavailable, or experiencing "
            "network connectivity issues."
        )

    if "cpu" in log:
        return "A process or service may be consuming excessive CPU resources."

    if "memory" in log:
        return "One or more processes may be consuming excessive memory."

    return "The exact cause cannot be determined from the available log message."


def get_recommended_action(incident: Incident):
    log = incident.log_message.lower()

    if "database connection" in log:
        return "Check PostgreSQL service status and verify the database connection configuration."

    if "cpu" in log:
        return "Identify high-CPU processes and reduce unnecessary workload or restart the affected service if required."

    if "memory" in log:
        return "Identify memory-consuming processes, release unused resources, and monitor memory usage."

    return "Review the related system logs and investigate the affected service."


def get_risk_level(severity: str):
    severity = severity.upper()
    if severity == "HIGH":
        return "HIGH RISK"
    if severity == "MEDIUM":
        return "MEDIUM RISK"
    return "LOW RISK"


@app.get("/")
def root():
    return {"message": "SentinelAI backend is running"}


@app.get("/status")
def get_status():
    db = SessionLocal()
    try:
        db.execute(__import__("sqlalchemy").text("SELECT 1"))
        database_status = "CONNECTED"
    except Exception:
        database_status = "DISCONNECTED"
    finally:
        db.close()

    return {
        "backend": "ONLINE",
        "database": database_status,
        "updated_at": datetime.now().isoformat(),
    }


@app.get("/incidents")
def get_incidents(
    search: str = Query("", description="Search incident text"),
    severity: str = Query("ALL", description="ALL, HIGH, MEDIUM or LOW")
):
    db = SessionLocal()
    try:
        query = db.query(Incident)

        if severity.upper() in {"HIGH", "MEDIUM", "LOW"}:
            query = query.filter(Incident.severity == severity.upper())

        incidents = query.order_by(Incident.timestamp.asc()).all()

        if search.strip():
            term = search.strip().lower()
            incidents = [
                item for item in incidents
                if term in item.log_message.lower()
                or term in item.incident_type.lower()
                or term in item.severity.lower()
            ]

        return [incident_to_dict(item) for item in incidents]
    finally:
        db.close()


@app.get("/incidents/{incident_id}")
def get_incident(incident_id: int):
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")
        return incident_to_dict(incident)
    finally:
        db.close()


@app.get("/incidents/{incident_id}/analysis")
def analyze_incident(incident_id: int):
    db = SessionLocal()
    try:
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(status_code=404, detail="Incident not found")

        return {
            "incident_id": incident.id,
            "analysis": get_ai_analysis(incident),
            "possible_cause": get_possible_cause(incident),
            "recommended_action": get_recommended_action(incident),
            "risk_level": get_risk_level(incident.severity),
        }
    finally:
        db.close()


@app.post("/analyze")
def analyze_all():
    db = SessionLocal()
    try:
        incidents = db.query(Incident).all()
        return {
            "message": "Log analysis completed",
            "total_incidents": len(incidents),
            "high": sum(1 for x in incidents if x.severity == "HIGH"),
            "medium": sum(1 for x in incidents if x.severity == "MEDIUM"),
            "low": sum(1 for x in incidents if x.severity == "LOW"),
        }
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
