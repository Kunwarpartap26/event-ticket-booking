from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.schemas.event import EventRequest
from app.services.event_service import (
    DuplicateEventCode,
    EventNotFound,
    EventService,
    PastEventDate,
)


def event_data(**changes):
    data = {
        "code": "ROCK1",
        "name": "Rock Night",
        "venue": "City Hall",
        "category": "concert",
        "starts_at": datetime.now(timezone.utc) + timedelta(days=7),
        "price": "499.00",
        "seats_available": 100,
    }
    return EventRequest(**{**data, **changes})


class FakeEventRepository:
    def __init__(self):
        self.events = {}
        self.next_id = 1

    def get_by_id(self, event_id):
        return self.events.get(event_id)

    def get_by_code(self, code):
        return next((e for e in self.events.values() if e.code == code), None)

    def list_upcoming(self, now):
        upcoming = [e for e in self.events.values() if e.starts_at > now]
        return sorted(upcoming, key=lambda e: e.starts_at)

    def add(self, event):
        event.id = self.next_id
        self.next_id += 1
        self.events[event.id] = event
        return event

    def save(self, event):
        return event

    def delete(self, event):
        del self.events[event.id]


@pytest.fixture
def service():
    return EventService(FakeEventRepository())


def test_create_uppercases_code(service):
    assert service.create(event_data(code="rock1")).code == "ROCK1"


def test_create_rejects_duplicate_code(service):
    service.create(event_data())
    with pytest.raises(DuplicateEventCode):
        service.create(event_data(code="rock1"))


def test_create_rejects_past_date(service):
    yesterday = datetime.now(timezone.utc) - timedelta(days=1)
    with pytest.raises(PastEventDate):
        service.create(event_data(starts_at=yesterday))


def test_list_hides_past_events(service):
    event = service.create(event_data())
    event.starts_at = datetime.now(timezone.utc) - timedelta(days=1)
    assert service.list_upcoming() == []


def test_update_can_keep_its_own_code(service):
    event = service.create(event_data())
    assert service.update(event.id, event_data(name="New name")).name == "New name"


def test_update_rejects_another_events_code(service):
    service.create(event_data())
    other = service.create(event_data(code="JAZZ1"))
    with pytest.raises(DuplicateEventCode):
        service.update(other.id, event_data())


def test_delete_removes_event(service):
    event = service.create(event_data())
    service.delete(event.id)
    assert service.list_upcoming() == []


def test_delete_unknown_event(service):
    with pytest.raises(EventNotFound):
        service.delete(99)


@pytest.mark.parametrize(
    "changes",
    [
        {"price": -1},
        {"seats_available": -1},
        {"seats_available": 1.5},
        {"category": "party"},
        {"name": ""},
        {"starts_at": "2030-01-01T10:00:00"},
    ],
)
def test_rejects_invalid_fields(changes):
    with pytest.raises(ValidationError):
        event_data(**changes)


def test_update_does_not_overwrite_seats(service):
    event = service.create(event_data(seats_available=100))
    event.seats_available = 90  # 10 booked while the edit form was open

    updated = service.update(event.id, event_data(name="New name", seats_available=100))

    assert updated.name == "New name"
    assert updated.seats_available == 90
