from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from threading import RLock
from uuid import uuid4

from .models import Incident, IncidentCreate, EventIn, now

DB_PATH = Path(os.getenv("NEXARAG_INCIDENT_DB_PATH", "data/incidents.sqlite3")).expanduser()
_lock = RLock()


@contextmanager
def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, created_at TEXT NOT NULL, payload TEXT NOT NULL)")
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def _save(incident: Incident) -> Incident:
    with _lock, _connect() as connection:
        connection.execute(
            "INSERT INTO incidents (id, created_at, payload) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET created_at=excluded.created_at, payload=excluded.payload",
            (incident.id, incident.created_at.isoformat(), incident.model_dump_json()),
        )
    return incident


def create_incident(data: IncidentCreate) -> Incident:
    incident = Incident(id=f"INC-{uuid4().hex[:8].upper()}", title=data.title, description=data.description, created_at=now())
    return _save(incident)


def get_incident(incident_id: str) -> Incident | None:
    with _lock, _connect() as connection:
        row = connection.execute("SELECT payload FROM incidents WHERE id = ?", (incident_id,)).fetchone()
    return Incident.model_validate_json(row["payload"]) if row else None


def list_incidents() -> list[Incident]:
    with _lock, _connect() as connection:
        rows = connection.execute("SELECT payload FROM incidents ORDER BY created_at DESC").fetchall()
    return [Incident.model_validate_json(row["payload"]) for row in rows]


def add_event(incident_id: str, event: EventIn) -> Incident:
    incident = get_incident(incident_id)
    if not incident:
        raise KeyError(incident_id)
    if event.timestamp is None:
        event.timestamp = now()
    incident.events.append(event)
    return _save(incident)


def replace_incident(incident: Incident) -> Incident:
    return _save(incident)


def clear() -> None:
    with _lock, _connect() as connection:
        connection.execute("DELETE FROM incidents")
