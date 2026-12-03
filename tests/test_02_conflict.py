# from helpers import free_seat, new_customer, seat_state


# def test_second_customer_cannot_hold_an_already_held_seat():
#     first = new_customer("перший")
#     session_id, seat = free_seat(first)
#     r = first.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
#     assert r.status_code == 201, r.text
#     first_booking = r.json()
#     try:
#         # Другий покупець бронює те саме місце. free_seat тут не викликаємо:
#         # він повернув би вже інше вільне місце, а нам потрібне саме зайняте.
#         second = new_customer("другий")

#         r = second.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})

#         assert r.status_code == 409, r.text
#         error = r.json()["error"]
#         assert error["code"] == "seat_already_held"
#         assert error["message"]
#         assert error["trace_id"] == r.headers.get("X-Trace-Id")

#         # Відмова нічого не змінила: місце досі під утриманням першого покупця,
#         # його бронь HELD, а в другого покупця броней немає.
#         assert seat_state(first, session_id, seat["id"]) == "held"
#         assert first.get(f"/bookings/{first_booking['id']}").json()["status"] == "HELD"
#         assert second.get("/bookings").json() == []
#     finally:
#         first.post(f"/bookings/{first_booking['id']}/cancel")


from helpers import check, free_seat, new_customer, seat_state


def test_second_customer_cannot_hold_an_already_held_seat():
    first = new_customer("перший")
    session_id, seat = free_seat(first)
    print(f"  Місце: ряд {seat['row_label']}, №{seat['seat_number']}, "
          f"seat_id={seat['id']}, session_id={session_id}")
    r = first.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})
    check("перший: створення, код відповіді", r.status_code, 201)
    first_booking = r.json()
    try:
        # Другий покупець бронює те саме місце. free_seat тут не викликаємо:
        # він повернув би вже інше вільне місце, а нам потрібне саме зайняте.
        second = new_customer("другий")

        r = second.post("/bookings", json={"session_id": session_id, "seat_ids": [seat["id"]]})

        check("другий: код відповіді", r.status_code, 409)
        error = r.json()["error"]
        check("другий: error.code", error["code"], "seat_already_held")
        print(f"  error.message: {error['message']!r}")
        assert error["message"]
        check("другий: error.trace_id збігається із заголовком X-Trace-Id",
              error["trace_id"], r.headers.get("X-Trace-Id"))

        # Відмова нічого не змінила: місце досі під утриманням першого покупця,
        # його бронь HELD, а в другого покупця броней немає.
        check("стан місця після відмови", seat_state(first, session_id, seat["id"]), "held")
        check("статус броні першого", first.get(f"/bookings/{first_booking['id']}").json()["status"], "HELD")
        check("кількість броней другого", len(second.get("/bookings").json()), 0)
    finally:
        first.post(f"/bookings/{first_booking['id']}/cancel")