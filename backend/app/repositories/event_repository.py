from datetime import datetime, time, timezone

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event
from app.schemas.event import EventSearch


class DuplicateEventCode(Exception):
    pass


class EventHasBookings(Exception):
    pass


class EventRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, event_id: int) -> Event | None:
        return self.session.get(Event, event_id)

    def get_by_code(self, code: str) -> Event | None:
        return self.session.scalar(select(Event).where(Event.code == code))

    def list_upcoming(self, now: datetime) -> list[Event]:
        query = select(Event).where(Event.starts_at > now).order_by(Event.starts_at)
        return list(self.session.scalars(query))

    def add(self, event: Event) -> Event:
        self.session.add(event)
        return self.save(event)

    def save(self, event: Event) -> Event:
        try:
            self.session.commit()
        except IntegrityError as error:
            self.session.rollback()
            raise DuplicateEventCode from error
        return event

    def delete(self, event: Event) -> None:
        self.session.delete(event)
        try:
            self.session.commit()
        except IntegrityError as error:  # bookings still point to this event
            self.session.rollback()
            raise EventHasBookings from error

    def take_seats(self, event_id: int, tickets: int) -> bool:
        # Check and update in one statement, so two requests cannot both win
        query = (
            update(Event)
            .where(Event.id == event_id, Event.seats_available >= tickets)
            .values(seats_available=Event.seats_available - tickets)
        )
        return self.session.execute(query).rowcount == 1

    def add_seats(self, event_id: int, seats: int) -> None:
        query = (
            update(Event)
            .where(Event.id == event_id)
            .values(seats_available=Event.seats_available + seats)
        )
        self.session.execute(query)

    def search(self, now: datetime, filters: EventSearch) -> list[Event]:
        conditions = [Event.starts_at > now]
        if filters.name:
            conditions.append(Event.name.icontains(filters.name, autoescape=True))
        if filters.venue:
            conditions.append(Event.venue.icontains(filters.venue, autoescape=True))
        if filters.category:
            conditions.append(Event.category == filters.category)
        if filters.date_from:
            start = datetime.combine(filters.date_from, time.min, timezone.utc)
            conditions.append(Event.starts_at >= start)
        if filters.date_to:
            end = datetime.combine(filters.date_to, time.max, timezone.utc)
            conditions.append(Event.starts_at <= end)
        if filters.min_price is not None:
            conditions.append(Event.price >= filters.min_price)
        if filters.max_price is not None:
            conditions.append(Event.price <= filters.max_price)
        query = select(Event).where(*conditions).order_by(Event.starts_at)
        return list(self.session.scalars(query))
