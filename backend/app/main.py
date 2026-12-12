from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import Base, engine
from app.routers import auth, bookings, events
from app.routers.errors import register_error_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)
register_error_handlers(app)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
