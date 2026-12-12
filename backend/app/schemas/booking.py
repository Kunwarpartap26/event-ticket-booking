from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.event import EventResponse


class BookRequest(BaseModel):
    # strict: rejects "2", 2.0 and true
    tickets: int = Field(strict=True, ge=1, le=1_000_000)


class AddSeatsRequest(BaseModel):
    seats: int = Field(strict=True, ge=1, le=1_000_000)


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    total_price: Decimal
    booked_at: datetime
    status: str
    event: EventResponse
