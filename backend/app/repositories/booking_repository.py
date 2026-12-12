from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking


class BookingRepository:
    def __init__(self, session: Session):
        self.session = session

    def add(self, booking: Booking) -> Booking:
        self.session.add(booking)
        self.session.commit()  # also commits the seats taken in this transaction
        return booking

    def get_by_id(self, booking_id: int) -> Booking | None:
        return self.session.get(Booking, booking_id)

    def list_for_user(self, user_id: int) -> list[Booking]:
        query = (
            select(Booking)
            .options(joinedload(Booking.event))
            .where(Booking.user_id == user_id)
            .order_by(Booking.booked_at.desc())
        )
        return list(self.session.scalars(query))

    def mark_cancelled(self, booking_id: int) -> bool:
        query = (
            update(Booking)
            .where(Booking.id == booking_id, Booking.status == "confirmed")
            .values(status="cancelled")
        )
        return self.session.execute(query).rowcount == 1

    def commit(self) -> None:
        self.session.commit()
