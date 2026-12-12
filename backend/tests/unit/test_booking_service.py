from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.models.booking import Booking
from app.models.event import Event
from app.services.booking_service import (
    AlreadyCancelled,
    BookingNotFound,
    BookingService,
    EventAlreadyStarted,
    NotBookingOwner,
    NotEnoughSeats,
)


def now():
    return datetime.now(timezone.utc)


class FakeEvents:
    def __init__(self, event):
        self.event = event

    def get_by_id(self, event_id):
        return self.event if event_id == self.event.id else None

    def take_seats(self, event_id, tickets):
        if tickets > self.event.seats_available:
            return False
        self.event.seats_available -= tickets
        return True

    def add_seats(self, event_id, seats):
        self.event.seats_available += seats


class FakeBookings:
    def __init__(self, event):
        self.event = event
        self.items = {}

    def add(self, booking):
        booking.id = len(self.items) + 1
        booking.event = self.event
        self.items[booking.id] = booking
        return booking

    def get_by_id(self, booking_id):
        return self.items.get(booking_id)

    def mark_cancelled(self, booking_id):
        booking = self.items[booking_id]
        if booking.status == "cancelled":
            return False
        booking.status = "cancelled"
        return True

    def commit(self):
        pass


@pytest.fixture
def event():
    return Event(id=1, price=Decimal("499.00"), seats_available=5,
                 starts_at=now() + timedelta(days=1))


@pytest.fixture
def service(event):
    return BookingService(FakeBookings(event), FakeEvents(event))


def test_booking_reduces_seats_and_records_details(service, event):
    booking = service.book(user_id=7, event_id=1, tickets=2)

    assert event.seats_available == 3
    assert (booking.user_id, booking.tickets) == (7, 2)
    assert booking.total_price == Decimal("998.00")
    assert booking.status == "confirmed"
    assert booking.booked_at <= now()


def test_total_price_does_not_follow_later_price_changes(service, event):
    booking = service.book(7, 1, 1)
    event.price = Decimal("999.00")
    assert booking.total_price == Decimal("499.00")


def test_cannot_book_more_than_available(service, event):
    with pytest.raises(NotEnoughSeats):
        service.book(7, 1, 6)
    assert event.seats_available == 5


def test_cannot_book_started_event(service, event):
    event.starts_at = now() - timedelta(minutes=1)
    with pytest.raises(EventAlreadyStarted):
        service.book(7, 1, 1)
    assert event.seats_available == 5


def test_cancel_returns_seats_only_once(service, event):
    booking = service.book(7, 1, 2)
    assert service.cancel(7, booking.id).status == "cancelled"
    with pytest.raises(AlreadyCancelled):
        service.cancel(7, booking.id)
    assert event.seats_available == 5


def test_only_owner_can_cancel(service):
    booking = service.book(7, 1, 1)
    with pytest.raises(NotBookingOwner):
        service.cancel(8, booking.id)


def test_cannot_cancel_after_start(service, event):
    booking = service.book(7, 1, 1)
    event.starts_at = now() - timedelta(minutes=1)
    with pytest.raises(EventAlreadyStarted):
        service.cancel(7, booking.id)


def test_cancel_unknown_booking(service):
    with pytest.raises(BookingNotFound):
        service.cancel(7, 99)
