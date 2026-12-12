"""Translate business errors into HTTP responses."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.repositories.event_repository import DuplicateEventCode, EventHasBookings
from app.services.booking_service import (
    AlreadyCancelled,
    BookingNotFound,
    EventAlreadyStarted,
    NotBookingOwner,
    NotEnoughSeats,
)
from app.services.event_service import EventNotFound, PastEventDate

ERRORS = {
    AlreadyCancelled: (409, "Booking is already cancelled"),
    BookingNotFound: (404, "Booking not found"),
    EventAlreadyStarted: (400, "Event has already started"),
    EventHasBookings: (409, "Event has bookings and cannot be deleted"),
    NotBookingOwner: (403, "You can only cancel your own booking"),
    NotEnoughSeats: (409, "Not enough seats available"),
    DuplicateEventCode: (409, "Event code already exists"),
    EventNotFound: (404, "Event not found"),
    PastEventDate: (400, "Event date must be in the future"),
}


def register_error_handlers(app: FastAPI) -> None:
    for error, (status, message) in ERRORS.items():

        def handler(request, exc, status=status, message=message):
            return JSONResponse({"detail": message}, status)

        app.add_exception_handler(error, handler)
