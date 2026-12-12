from datetime import datetime, timezone

from app.models.booking import Booking
from app.services.event_service import EventNotFound


class NotEnoughSeats(Exception):
    pass


class EventAlreadyStarted(Exception):
    pass


class BookingNotFound(Exception):
    pass


class NotBookingOwner(Exception):
    pass


class AlreadyCancelled(Exception):
    pass


class BookingService:
    def __init__(self, bookings, events):
        self.bookings = bookings
        self.events = events

    def book(self, user_id: int, event_id: int, tickets: int) -> Booking:
        event = self.events.get_by_id(event_id)
        if not event:
            raise EventNotFound
        now = datetime.now(timezone.utc)
        if event.starts_at <= now:
            raise EventAlreadyStarted
        total_price = event.price * tickets
        if not self.events.take_seats(event_id, tickets):
            raise NotEnoughSeats
        return self.bookings.add(
            Booking(
                user_id=user_id,
                event_id=event_id,
                tickets=tickets,
                total_price=total_price,
                booked_at=now,
                status="confirmed",
            )
        )

    def cancel(self, user_id: int, booking_id: int) -> Booking:
        booking = self.bookings.get_by_id(booking_id)
        if not booking:
            raise BookingNotFound
        if booking.user_id != user_id:
            raise NotBookingOwner
        if booking.event.starts_at <= datetime.now(timezone.utc):
            raise EventAlreadyStarted
        if not self.bookings.mark_cancelled(booking_id):
            raise AlreadyCancelled
        self.events.add_seats(booking.event_id, booking.tickets)
        self.bookings.commit()
        return booking

    def list_for_user(self, user_id: int) -> list[Booking]:
        return self.bookings.list_for_user(user_id)
