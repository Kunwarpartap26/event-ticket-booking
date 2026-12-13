# Event Ticket Booking System

A full-stack app where users search and book event tickets, and admins manage events.

**Stack:** FastAPI, PostgreSQL, SQLAlchemy, JWT, React, Vite, Tailwind CSS.

## Features
- Registration and login with strong password rules
- Event search by name, venue, category, date range and price range
- Booking and cancellation, protected against overselling
- Admin: add, edit and delete events, and add seats

## Architecture
The backend is layered: routers (HTTP), services (business rules), repositories (database).

## Quick start
~~~bash
bash run.sh
~~~
Works in GitHub Codespaces. Elsewhere it needs bash, Python 3.12, Node 22 and Docker.
Demo admin (local use only): `admin@example.com` / `Admin@12345`. Press Ctrl+C to stop.

## Run in GitHub Codespaces
Create a codespace. PostgreSQL, Python and Node are set up by the devcontainer.

## Run locally
You need Python 3.12, Node 22 and PostgreSQL 16. Commands are for bash.

~~~bash
createdb -U postgres events
export DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/events
python -m venv .venv && source .venv/bin/activate   # Git Bash: .venv/Scripts/activate
pip install -r requirements.txt
~~~

Change the user and password in `DATABASE_URL` to match your PostgreSQL.
Set `JWT_SECRET` to a random string of at least 32 characters to keep logins across restarts.

## Start the app
Backend (terminal 1):

~~~bash
python -m uvicorn app.main:app --app-dir backend --reload
~~~

Frontend (terminal 2):

~~~bash
cd frontend
npm install
npm run dev
~~~

Open http://localhost:5173. API docs are at http://localhost:8000/docs.

Create an admin (with `DATABASE_URL` set):

~~~bash
PYTHONPATH=backend python -m app.seed_admin
~~~

## Tests
~~~bash
python -m pytest --cov=app
~~~
Tests use a separate `events_test` database, created automatically.
Results are in [TEST_REPORT.txt](TEST_REPORT.txt). There are no automated frontend tests.

## Decisions
- Events with any booking, even cancelled, cannot be deleted, to keep history.
- Editing an event does not change seats, so it cannot overwrite bookings.
- Booking takes seats with one conditional database update.
- Admins are created by a seed script, never through registration.
- The token is kept in `localStorage`: simple, but exposed if the site has an XSS flaw.
- Times are stored with a timezone; date filters use UTC.

## Limitations
- No database migrations: tables are created on startup.

## Troubleshooting
If a Codespaces port shows 502, check both servers are running, then stop forwarding
the port and forward it again.

## Screenshots

Most screenshots were taken at 50% browser zoom to capture the full page. At normal
zoom the layout looks different and you will need to scroll.

### Registration
![Registration screen](screenshots/register.png)

### Normal user
![Normal user view 1](screenshots/shot5norm.png)

![Normal user view 2](screenshots/shot6norm.png)

![Normal user view 3](screenshots/shot7norm.png)

### Admin
![Admin view 1](screenshots/shot1.png)

![Admin view 2](screenshots/shot2.png)

![Admin view 3](screenshots/shot3.png)

![Admin view 4](screenshots/shot4.png)

## My AI Usage
**Tool:** Claude (Anthropic).

**How I used it:** Claude planned the build with me, wrote the tests and code, and
suggested options. I made the decisions, ran and committed the code, tested it in the
browser and chose the design direction. Chat history is in `prompts/`.

**Design references:** a festival landing page concept, the Nova Sound Fest concept,
A2Z Creatives, a purple portfolio, the PolkaDot page and a movie ticket app concept.
No images, logos or text were copied.

**Reflection:**
TODO

## Port already in use
If `run.sh` reports that port 8000 or 5173 is in use, stop any servers already
running (Ctrl+C in their terminals), then run it again.
