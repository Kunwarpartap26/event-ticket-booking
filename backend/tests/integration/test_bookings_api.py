from concurrent.futures import ThreadPoolExecutor

import pytest

EVENT = {
    "code": "ROCK1",
    "name": "Rock Night",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2099-01-01T18:00:00Z",
    "price": "499.00",
    "seats_available": 5,
}


@pytest.fixture
def event_url(client, admin):
    event = client.post("/api/events", json=EVENT, headers=admin).json()
    return f"/api/events/{event['id']}"


def seats_left(client, headers):
    return client.get("/api/events", headers=headers).json()[0]["seats_available"]


def test_book_list_and_cancel(client, user, event_url):
    booked = client.post(f"{event_url}/book", json={"tickets": 2}, headers=user)
    assert booked.status_code == 201
    assert booked.json()["total_price"] == "998.00"
    assert seats_left(client, user) == 3

    mine = client.get("/api/bookings/me", headers=user).json()
    assert mine[0]["event"]["name"] == "Rock Night"

    cancel_url = f"/api/bookings/{booked.json()['id']}/cancel"
    assert client.post(cancel_url, headers=user).json()["status"] == "cancelled"
    assert seats_left(client, user) == 5
    assert client.post(cancel_url, headers=user).status_code == 409


@pytest.mark.parametrize("tickets", [0, -1, 1.5, 2.0, "2", True, None])
def test_invalid_ticket_count(client, user, event_url, tickets):
    response = client.post(f"{event_url}/book", json={"tickets": tickets}, headers=user)
    assert response.status_code == 422
    assert seats_left(client, user) == 5


def test_add_seats_is_admin_only(client, admin, user, event_url):
    url = f"{event_url}/add-seats"
    assert client.post(url, json={"seats": 50}, headers=user).status_code == 403
    assert client.post(url, json={"seats": 0}, headers=admin).status_code == 422
    response = client.post(url, json={"seats": 50}, headers=admin)
    assert response.json()["seats_available"] == 55


def test_booked_event_cannot_be_deleted(client, admin, user, event_url):
    client.post(f"{event_url}/book", json={"tickets": 1}, headers=user)
    assert client.delete(event_url, headers=admin).status_code == 409


def test_simultaneous_bookings_never_oversell(client, user, event_url):
    def book(_):
        return client.post(f"{event_url}/book", json={"tickets": 1}, headers=user).status_code

    with ThreadPoolExecutor(max_workers=10) as pool:
        codes = sorted(pool.map(book, range(10)))

    assert codes == [201] * 5 + [409] * 5
    assert seats_left(client, user) == 0
