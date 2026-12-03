from helpers import check, free_seat, new_customer, seat_state


def test_cancel_booking_releases_seat():
    client = new_customer()
    session_id, seat = free_seat(client)
    print(f"  Місце: ряд {seat['row_label']}, №{seat['seat_number']}, "
          f"seat_id={seat['id']}, session_id={session_id}")
    r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
    check("створення: код відповіді", r.status_code, 201)
    booking = r.json()
    cancelled = False
    try:
        check("створення: статус броні", booking["status"], "HELD")
        check("створення: стан місця", seat_state(client, session_id, seat["id"]), "held")

        r = client.post(f"/bookings/{booking['id']}/cancel")

        check("cancel: код відповіді", r.status_code, 200)
        check("cancel: статус броні", r.json()["status"], "CANCELLED")
        cancelled = True
        check("після cancel: статус броні в GET", client.get(f"/bookings/{booking['id']}").json()["status"], "CANCELLED")
        check("після cancel: стан місця", seat_state(client, session_id, seat["id"]), "available")
    finally:
        if not cancelled:
            client.post(f"/bookings/{booking['id']}/cancel")
        client.delete(f"/bookings/{booking['id']}")    