from sqlalchemy import select

from app.models.item import Item
from app.models.order import Order
from app.models.user import User
from tests.utils import approve_item, create_item


def _user_id(db, student_id: str) -> int:
    return db.scalar(select(User.id).where(User.student_id == student_id))


def test_order_flow_and_permissions(
    client, db, student, other_student, make_user, auth, admin
):
    make_user("20260003")
    third = auth("20260003")
    item_id = create_item(client, student)
    approve_item(client, admin, item_id)

    own = client.post(
        "/api/v1/orders", headers=student, json={"item_id": item_id}
    )
    assert own.status_code == 400

    created = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    )
    assert created.status_code == 201
    order_id = created.json()["data"]["order_id"]

    duplicate = client.post(
        "/api/v1/orders", headers=third, json={"item_id": item_id}
    )
    assert duplicate.status_code == 400

    buyer_confirm = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=other_student,
        json={"status": 1},
    )
    assert buyer_confirm.status_code == 403

    seller_confirm = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=student,
        json={"status": 1},
    )
    assert seller_confirm.status_code == 200

    completed = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=other_student,
        json={"status": 2},
    )
    assert completed.status_code == 200

    db.expire_all()
    assert db.get(Item, item_id).status == 3
    assert client.get("/api/v1/items").json()["data"]["total"] == 0

    cancel_after_complete = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=student,
        json={"status": 3},
    )
    assert cancel_after_complete.status_code == 400


def test_cancel_frees_item_for_new_order(
    client, student, other_student, make_user, auth, admin
):
    make_user("20260003")
    third = auth("20260003")
    item_id = create_item(client, student)
    approve_item(client, admin, item_id)

    order_id = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    ).json()["data"]["order_id"]

    cancelled = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=other_student,
        json={"status": 3},
    )
    assert cancelled.status_code == 200

    new_order = client.post(
        "/api/v1/orders", headers=third, json={"item_id": item_id}
    )
    assert new_order.status_code == 201


def test_want_buy_reverses_buyer_and_seller(
    client, db, student, other_student, admin
):
    make_user_id = _user_id(db, "20260001")
    item_id = create_item(
        client, student, title="求购教材", type=2, price=None
    )
    approve_item(client, admin, item_id)

    order_id = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    ).json()["data"]["order_id"]

    db.rollback()
    order = db.get(Order, order_id)
    assert order.buyer_id == make_user_id
    assert order.seller_id == _user_id(db, "20260002")

    owner_confirm = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=student,
        json={"status": 1},
    )
    assert owner_confirm.status_code == 403

    seller_confirm = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=other_student,
        json={"status": 1},
    )
    assert seller_confirm.status_code == 200


def test_order_access_and_authentication(
    client, student, other_student, make_user, auth, admin
):
    make_user("20260003")
    third = auth("20260003")
    item_id = create_item(client, student)
    approve_item(client, admin, item_id)

    order_id = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    ).json()["data"]["order_id"]

    outsider = client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=third,
        json={"status": 1},
    )
    assert outsider.status_code == 403

    anonymous = client.post("/api/v1/orders", json={"item_id": item_id})
    assert anonymous.status_code == 401


def test_order_meeting_and_contact_info(
    client, db, student, other_student, admin
):
    seller = db.scalar(select(User).where(User.student_id == "20260001"))
    buyer = db.scalar(select(User).where(User.student_id == "20260002"))
    seller.phone = "13800000001"
    buyer.phone = "13800000002"
    db.commit()

    item_id = create_item(client, student)
    approve_item(client, admin, item_id)

    order_id = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    ).json()["data"]["order_id"]

    mine = client.get("/api/v1/orders/my", headers=other_student)
    assert mine.status_code == 200
    row = mine.json()["data"]["list"][0]
    assert row["buyer_phone"] == "13800000002"
    assert row["seller_phone"] == "13800000001"
    assert row["item_contact_info"] == "微信：test_contact"
    assert row["meeting_place"] is None

    public_item = client.get(f"/api/v1/items/{item_id}").json()["data"]
    assert "phone" not in public_item

    saved = client.put(
        f"/api/v1/orders/{order_id}/meeting",
        headers=other_student,
        json={
            "meeting_time": "2026-12-20T15:00:00",
            "meeting_place": "图书馆东门",
            "contact_note": "到了打电话",
        },
    )
    assert saved.status_code == 200, saved.text
    assert saved.json()["data"]["meeting_place"] == "图书馆东门"

    db.rollback()
    order = db.get(Order, order_id)
    assert order.meeting_place == "图书馆东门"
    assert order.contact_note == "到了打电话"
    assert order.meeting_time is not None


def test_order_meeting_permissions_and_finished_order(
    client, student, other_student, make_user, auth, admin
):
    make_user("20260003")
    third = auth("20260003")
    item_id = create_item(client, student)
    approve_item(client, admin, item_id)

    order_id = client.post(
        "/api/v1/orders", headers=other_student, json={"item_id": item_id}
    ).json()["data"]["order_id"]

    outsider = client.put(
        f"/api/v1/orders/{order_id}/meeting",
        headers=third,
        json={"meeting_place": "图书馆东门"},
    )
    assert outsider.status_code == 403

    missing = client.put(
        "/api/v1/orders/999999/meeting",
        headers=other_student,
        json={"meeting_place": "图书馆东门"},
    )
    assert missing.status_code == 404

    client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=student,
        json={"status": 1},
    )
    client.put(
        f"/api/v1/orders/{order_id}/status",
        headers=other_student,
        json={"status": 2},
    )

    finished = client.put(
        f"/api/v1/orders/{order_id}/meeting",
        headers=other_student,
        json={"meeting_place": "图书馆东门"},
    )
    assert finished.status_code == 400
