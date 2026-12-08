from helpers import check, free_seat, new_customer, seat_state


def test_buy_one_seat_from_hold_to_sold():
    client = new_customer()
    session_id, seat = free_seat(client)
    print(f"  Місце: ряд {seat['row_label']}, №{seat['seat_number']}, ціна {seat['price_uah']} грн, "
          f"seat_id={seat['id']}, session_id={session_id}")
    r = client.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
    check("створення: код відповіді", r.status_code, 201)
    booking = r.json()
    try:
        check("створення: статус броні", booking["status"], "HELD")
        check("створення: ціна місця", booking["items"][0]["price_uah"], seat["price_uah"])
        check("створення: total_uah", booking["total_uah"], seat["price_uah"])
        check("створення: місця в броні", [item["seat_id"] for item in booking["items"]], [seat["id"]])

        r = client.post(f"/bookings/{booking['id']}/confirm")

        check("confirm: код відповіді", r.status_code, 200)
        check("confirm: статус броні", r.json()["status"], "CONFIRMED")
        check("confirm: total_uah", r.json()["total_uah"], seat["price_uah"])

        my = client.get("/bookings").json()
        check("список: кількість броней", len(my), 1)
        check("список: id броні", my[0]["id"], booking["id"])
        check("список: статус броні", my[0]["status"], "CONFIRMED")

        check("стан місця після confirm", seat_state(client, session_id, seat["id"]), "sold")
    finally:
        client.post(f"/bookings/{booking['id']}/cancel")