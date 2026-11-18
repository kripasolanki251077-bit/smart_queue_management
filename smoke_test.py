"""Exercise the queue without opening a browser. Safe to run more than once."""

import os
import re
import tempfile

fd, database_path = tempfile.mkstemp(prefix="careline-", suffix=".db")
os.close(fd)
os.environ["CARELINE_DB"] = database_path
os.environ["CARELINE_SECRET_KEY"] = "careline-smoke-secret"

from app import app  # noqa: E402

app.config["TESTING"] = True


def csrf(client, path):
    page = client.get(path)
    assert page.status_code == 200, path
    match = re.search(r'name="csrf_token" value="([^"]+)"', page.get_data(as_text=True))
    assert match, "CSRF token missing on " + path
    return match.group(1)


def post_form(client, path, payload):
    payload = dict(payload)
    payload["csrf_token"] = csrf(client, path if path != "/visit" else "/join")
    return client.post(path, data=payload, follow_redirects=False)


def main():
    client = app.test_client()
    assert b"Hold your place" in client.get("/").data

    bad = post_form(client, "/join", {
        "full_name": "A",
        "mobile": "123",
        "department_id": "1",
        "service_id": "1",
    })
    assert bad.status_code == 200
    assert b"10-digit" in bad.data

    departments = client.get("/").data.decode()
    assert "ENT" in departments

    with app.app_context():
        import database
        depts = database.list_departments()
    ent = next(item for item in depts if item["code"] == "EN")
    service_id = ent["services"][0]["id"]

    created = post_form(client, "/join", {
        "full_name": "Neha Varma",
        "mobile": "9847011122",
        "department_id": ent["id"],
        "service_id": service_id,
    })
    assert created.status_code == 302, created.data
    location = created.headers["Location"]
    public_ref = location.rstrip("/").split("/")[-1]
    tracking = client.get(location)
    assert b"EN-" in tracking.data

    duplicate = post_form(client, "/join", {
        "full_name": "Neha Varma",
        "mobile": "9847011122",
        "department_id": ent["id"],
        "service_id": service_id,
    })
    assert b"already has an active token" in duplicate.data

    visit = client.get(f"/api/visits/{public_ref}").get_json()
    assert visit["visit"]["status"] == "waiting"
    assert visit["visit"]["people_ahead"] == 0
    qr = client.get(f"/visit/{public_ref}/qr.png")
    assert qr.status_code == 200 and qr.data.startswith(b"\x89PNG")
    verify = client.get(f"/verify/{public_ref}")
    assert b"Neha Varma" in verify.data

    login = client.post("/admin/login", data={
        "username": "desk",
        "password": "wrong",
        "csrf_token": csrf(client, "/admin/login"),
    })
    assert b"not recognised" in login.data

    signed = client.post("/admin/login", data={
        "username": "desk",
        "password": "Desk@2026",
        "csrf_token": csrf(client, "/admin/login"),
    }, follow_redirects=True)
    assert b"Queue desk" in signed.data
    blocked = client.post("/admin/api/priority", json={"public_ref": public_ref}, headers={
        "X-CSRFToken": csrf(client, "/admin"),
    })
    assert blocked.status_code == 400

    client.post("/admin/logout", data={"csrf_token": csrf(client, "/admin")})
    admin_page = client.post("/admin/login", data={
        "username": "admin",
        "password": "Careline@2026",
        "csrf_token": csrf(client, "/admin/login"),
    }, follow_redirects=True)
    assert b"Asha Menon" in admin_page.data

    header = {"X-CSRFToken": csrf(client, "/admin")}
    promoted = client.post("/admin/api/priority", json={"public_ref": public_ref}, headers=header)
    assert promoted.status_code == 200, promoted.get_json()

    called = client.post("/admin/api/call-next", json={"department_id": ent["id"]}, headers=header)
    assert called.status_code == 200, called.get_json()
    assert client.get(f"/api/visits/{public_ref}").get_json()["visit"]["status"] == "serving"

    done = client.post("/admin/api/complete", json={"department_id": ent["id"]}, headers=header)
    assert done.status_code == 200
    assert client.get(f"/api/visits/{public_ref}").get_json()["visit"]["status"] == "completed"

    second = post_form(client, "/join", {
        "full_name": "Omar Das",
        "mobile": "9745123490",
        "department_id": ent["id"],
        "service_id": service_id,
    })
    second_ref = second.headers["Location"].rstrip("/").split("/")[-1]
    skipped = client.post("/admin/api/skip", json={"department_id": ent["id"]}, headers=header)
    assert skipped.status_code == 200, skipped.get_json()
    assert client.get(f"/api/visits/{second_ref}").get_json()["visit"]["status"] == "skipped"

    third = post_form(client, "/join", {
        "full_name": "Isha Rao",
        "mobile": "9812340099",
        "department_id": ent["id"],
        "service_id": service_id,
    })
    third_ref = third.headers["Location"].rstrip("/").split("/")[-1]
    client.post("/admin/api/call-next", json={"department_id": ent["id"]}, headers=header)
    reset = client.post("/admin/api/reset", json={"department_id": ent["id"], "confirm": "RESET"}, headers=header)
    assert reset.status_code == 200, reset.get_json()
    assert client.get(f"/api/visits/{third_ref}").get_json()["visit"]["status"] == "cancelled"

    history = client.get("/history?mobile=9847011122")
    assert b"Neha" not in history.data or b"EN-" in history.data
    charts = client.get("/admin/api/analytics").get_json()
    assert charts["daily"]["values"] and len(charts["daily"]["labels"]) == 7
    assert "completed" in charts["status"]

    naked = client.post("/admin/api/call-next", json={"department_id": ent["id"]})
    assert naked.status_code == 400

    print("Smoke test passed.")


if __name__ == "__main__":
    try:
        main()
    finally:
        if os.path.exists(database_path):
            os.remove(database_path)
