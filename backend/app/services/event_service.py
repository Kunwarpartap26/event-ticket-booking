from datetime import datetime, timezone

from app.models.event import Event
from app.repositories.event_repository import DuplicateEventCode
from app.schemas.event import EventRequest, EventSearch


class EventNotFound(Exception):
    pass


class PastEventDate(Exception):
    pass


class EventService:
    def __init__(self, events):
        self.events = events

    def list_upcoming(self) -> list[Event]:
        return self.events.list_upcoming(datetime.now(timezone.utc))

    def create(self, data: EventRequest) -> Event:
        return self.events.add(Event(**self._validated(data)))

    def update(self, event_id: int, data: EventRequest) -> Event:
        event = self._get(event_id)
        changes = self._validated(data, event_id)
        # Seats change only through booking, cancelling and add-seats
        changes.pop("seats_available")
        for field, value in changes.items():
            setattr(event, field, value)
        return self.events.save(event)

    def delete(self, event_id: int) -> None:
        self.events.delete(self._get(event_id))

    def add_seats(self, event_id: int, seats: int) -> Event:
        event = self._get(event_id)
        self.events.add_seats(event_id, seats)
        return self.events.save(event)

    def _get(self, event_id: int) -> Event:
        event = self.events.get_by_id(event_id)
        if not event:
            raise EventNotFound
        return event

    def _validated(self, data: EventRequest, event_id: int | None = None) -> dict:
        if data.starts_at <= datetime.now(timezone.utc):
            raise PastEventDate
        code = data.code.upper()
        existing = self.events.get_by_code(code)
        if existing and existing.id != event_id:
            raise DuplicateEventCode
        return {**data.model_dump(), "code": code}

    def search(self, filters: EventSearch) -> list[Event]:
        return self.events.search(datetime.now(timezone.utc), filters)
