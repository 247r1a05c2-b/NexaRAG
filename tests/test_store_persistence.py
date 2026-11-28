from backend import store
from backend.models import EventIn, IncidentCreate


def test_incident_records_persist_and_can_be_reloaded(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", tmp_path / "incidents.sqlite3")
    store.clear()
    incident = store.create_incident(IncidentCreate(title="Database outage", description="Connection pool exhausted"))
    store.add_event(incident.id, EventIn(source_type="log", service="checkout", message="connection timeout"))
    reloaded = store.get_incident(incident.id)
    assert reloaded is not None
    assert reloaded.title == "Database outage"
    assert len(reloaded.events) == 1
    assert reloaded.events[0].message == "connection timeout"
    assert store.list_incidents()[0].id == incident.id
