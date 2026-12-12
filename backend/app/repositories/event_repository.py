from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.event import Event


class DuplicateEventCode(Exception):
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
        self.session.commit()
