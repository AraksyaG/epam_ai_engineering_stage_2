"""One-command demo of the human-in-the-loop approval flow (for screenshots).

Runs the whole cycle in-process against the FastAPI admin app, printing each step
so it can be captured in a single screenshot. No VPN needed.

    python scripts/demo_approval.py
"""
from __future__ import annotations

import json

from fastapi.testclient import TestClient

from parking_chatbot import reservation_store
from parking_chatbot.admin_service import create_app
from parking_chatbot.config import get_settings
from parking_chatbot.reservation import Reservation


def show(title: str, data) -> None:
    print(f"\n=== {title} ===")
    print(json.dumps(data, indent=2) if not isinstance(data, str) else data)


def main() -> None:
    reservation_store.init_store()
    token = get_settings().admin_api_token
    headers = {"Authorization": f"Bearer {token}"}
    client = TestClient(create_app())

    # 1. A user submits a reservation (via the chatbot in real use).
    record = reservation_store.create_reservation(
        Reservation(first_name="Araksya", last_name="Gevorgyan",
                    car_number="00 oo 000", period="2026-07-15 09:00 to 18:00")
    )
    show("1. USER submitted a reservation", {"ref": record["ref"], "status": record["status"]})

    # 2. The administrator lists what is waiting for approval.
    pending = client.get("/pending", headers=headers).json()
    show("2. ADMIN sees the pending queue  (GET /pending)", pending)

    # 3. The administrator replies in free text; the AdminAgent interprets it.
    print(f"\n=== 3. ADMIN replies (free text) ===\n\"approve, looks fine\"")
    resp = client.post(
        f"/reservations/{record['ref']}/decision",
        json={"reply": "approve, looks fine", "admin": "robert"},
        headers=headers,
    ).json()
    show("4. Result  (POST /reservations/{ref}/decision)", resp)

    print("\nThe free-text reply was interpreted into status = "
          f"'{resp.get('status')}'.")


if __name__ == "__main__":
    main()
