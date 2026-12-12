from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.repositories.event_repository import EventRepository
from app.routers.dependencies import get_current_user, require_admin
from app.routers.bookings import get_booking_service
from app.schemas.booking import AddSeatsRequest, BookingResponse, BookRequest
from app.schemas.event import EventRequest, EventResponse, EventSearch
from app.services.booking_service import BookingService
from app.services.event_service import EventService

router = APIRouter(prefix="/api/events", tags=["events"])
admin_only = [Depends(require_admin)]


def get_event_service(session: Session = Depends(get_db)) -> EventService:
    return EventService(EventRepository(session))


@router.get("", response_model=list[EventResponse], dependencies=[Depends(get_current_user)])
def list_events(service: EventService = Depends(get_event_service)):
    return service.list_upcoming()


@router.post("", response_model=EventResponse, status_code=201, dependencies=admin_only)
def create_event(data: EventRequest, service: EventService = Depends(get_event_service)):
    return service.create(data)


@router.put("/{event_id}", response_model=EventResponse, dependencies=admin_only)
def update_event(
    event_id: int, data: EventRequest, service: EventService = Depends(get_event_service)
):
    return service.update(event_id, data)


@router.delete("/{event_id}", status_code=204, dependencies=admin_only)
def delete_event(event_id: int, service: EventService = Depends(get_event_service)):
    service.delete(event_id)


@router.get(
    "/search", response_model=list[EventResponse], dependencies=[Depends(get_current_user)]
)
def search_events(
    filters: Annotated[EventSearch, Query()],
    service: EventService = Depends(get_event_service),
):
    return service.search(filters)


@router.post("/{event_id}/book", response_model=BookingResponse, status_code=201)
def book_event(
    event_id: int,
    data: BookRequest,
    user: User = Depends(get_current_user),
    service: BookingService = Depends(get_booking_service),
):
    return service.book(user.id, event_id, data.tickets)


@router.post("/{event_id}/add-seats", response_model=EventResponse, dependencies=admin_only)
def add_seats(
    event_id: int, data: AddSeatsRequest, service: EventService = Depends(get_event_service)
):
    return service.add_seats(event_id, data.seats)
