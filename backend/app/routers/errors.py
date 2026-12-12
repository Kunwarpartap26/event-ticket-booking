"""Translate business errors into HTTP responses."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.repositories.event_repository import DuplicateEventCode
from app.services.event_service import EventNotFound, PastEventDate

ERRORS = {
    DuplicateEventCode: (409, "Event code already exists"),
    EventNotFound: (404, "Event not found"),
    PastEventDate: (400, "Event date must be in the future"),
}


def register_error_handlers(app: FastAPI) -> None:
    for error, (status, message) in ERRORS.items():

        def handler(request, exc, status=status, message=message):
            return JSONResponse({"detail": message}, status)

        app.add_exception_handler(error, handler)
