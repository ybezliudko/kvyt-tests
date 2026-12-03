import uuid

import httpx

import os

BASE_URL = "http://localhost:8080/api/v1"


def _logger(label):
    """Друкує кожну відповідь, підписану покупцем, який зробив запит."""
    def log_response(response):
        response.read()
        request = response.request
        path = request.url.path
        trace = response.headers.get("X-Trace-Id", "-")
        extra = ""
        try:
            if response.status_code >= 409:
                extra = f"\n    тіло: {response.text}"
            elif request.method == "POST" and path.endswith("/bookings"):
                extra = f" booking_id={response.json()['id']}"
            elif request.method == "GET" and path.endswith("/bookings"):
                extra = f" броней у списку: {len(response.json())}"
        except ValueError:
            pass
        print(f"[{label}] {request.method} {path} -> {response.status_code}{extra}  trace_id={trace}")
    return log_response


def new_customer(role=None):
    """Новий користувач на кожен тест: ні з ким не ділить броні й налаштування.

    role: необов'язковий підпис («перший», «другий») для виводу в терміналі.
    """
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"
    password = os.environ.get("KVYT_PASSWORD")
    assert password, "Задай пароль перед запуском: $env:KVYT_PASSWORD = '...'"
    r = httpx.post(f"{BASE_URL}/auth/register",
                   json={"email": email, "password": password, "full_name": "Тест Покупець"})
    assert r.status_code == 201, r.text
    short_name = email.split("@")[0]
    label = f"{role}: {short_name}" if role else short_name
    print(f"[{label}] зареєстровано, user_id={r.json()['id']}, email={email}")
    token = httpx.post(f"{BASE_URL}/auth/login",
                       json={"email": email, "password": password}).json()["access_token"]
    return httpx.Client(base_url=BASE_URL, headers={"Authorization": f"Bearer {token}"},
                        event_hooks={"response": [_logger(label)]})


def free_seat(client):
    """Вільне місце просто зараз, а не «місце A1 з сиду»."""
    event_id = client.get("/events").json()["items"][2]["id"]
    session_id = client.get(f"/events/{event_id}/sessions").json()[1]["id"]
    seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
    return session_id, next(place for place in seats if place["state"] == "available")


def seat_state(client, session_id, seat_id):
    seats = client.get(f"/sessions/{session_id}/seats").json()["seats"]
    return next(place for place in seats if place["id"] == seat_id)["state"]


def check(description, actual, expected):
    """Перевірка, яка друкує фактичне значення, а не мовчить, коли все добре."""
    ok = actual == expected
    print(f"  [{'OK' if ok else 'FAIL'}] {description}: {actual!r}" + ("" if ok else f" (очікувалось {expected!r})"))
    assert ok, f"{description}: отримано {actual!r}, очікувалось {expected!r}"