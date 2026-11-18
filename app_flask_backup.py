"""
Careline — smart virtual queue for Harbourview Outpatient Centre.

Run with the project virtual environment:
    python app.py
Then open http://127.0.0.1:5000
"""

import io
from datetime import timedelta
from functools import wraps

import qrcode
from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from flask_socketio import SocketIO
from flask_wtf.csrf import CSRFProtect, generate_csrf

import database
from config import CLINIC, DEMO_ACCOUNTS, Config

app = Flask(__name__)
app.config.from_object(Config)
app.permanent_session_lifetime = timedelta(hours=10)
csrf = CSRFProtect(app)
socketio = SocketIO(app, async_mode="threading", cors_allowed_origins="*")

database.init_db()


@app.context_processor
def inject_globals():
    return {
        "csrf_token": generate_csrf,
        "clinic": CLINIC,
        "current_admin": (
            {
                "name": session.get("admin_name"),
                "role": session.get("admin_role"),
                "can_prioritize": session.get("can_prioritize", False),
            }
            if session.get("admin_id")
            else None
        ),
    }


@app.after_request
def security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    return response


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin_id"):
            if request.path.startswith("/admin/api") or request.is_json:
                return jsonify({"ok": False, "error": "Sign in required."}), 401
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)

    return wrapper


def broadcast(department_id, action, token_code=None):
    socketio.emit(
        "queue_changed",
        {
            "department_id": department_id,
            "action": action,
            "token_code": token_code,
        },
    )


def _form_values():
    return {
        "full_name": "",
        "mobile": "",
        "department_id": "",
        "service_id": "",
    }


@app.route("/")
def index():
    return render_template(
        "index.html",
        departments=database.list_departments(),
        stats=database.public_stats(),
    )


@app.route("/join", methods=["GET", "POST"])
def join():
    departments = database.list_departments()
    errors = {}
    values = _form_values()
    existing = None
    if request.method == "GET":
        code = (request.args.get("department") or "").upper()
        match = next((item for item in departments if item["code"] == code), None)
        if match:
            values["department_id"] = match["id"]
    if request.method == "POST":
        result = database.create_visit(
            request.form.get("full_name"),
            request.form.get("mobile"),
            request.form.get("department_id"),
            request.form.get("service_id"),
        )
        if result.get("ok"):
            broadcast(result["department_id"], "joined")
            return redirect(url_for("tracking", public_ref=result["public_ref"]))
        errors = result.get("errors", {})
        values = result.get("values", values)
        if result.get("existing_ref"):
            existing = result
    return render_template(
        "patient.html",
        departments=departments,
        errors=errors,
        values=values,
        existing=existing,
    )


@app.route("/visit/<public_ref>")
def tracking(public_ref):
    visit = database.get_visit(public_ref)
    if not visit:
        abort(404)
    return render_template("tracking.html", visit=visit)


@app.route("/visit/<public_ref>/qr.png")
def visit_qr(public_ref):
    visit = database.get_visit(public_ref)
    if not visit:
        abort(404)
    target = url_for("verify", public_ref=public_ref, _external=True)
    image = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    image.add_data(target)
    image.make(fit=True)
    picture = image.make_image(fill_color="#0F3D66", back_color="#FFFFFF")
    buffer = io.BytesIO()
    picture.save(buffer, format="PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png", max_age=120)


@app.route("/visit/<public_ref>/cancel", methods=["POST"])
def cancel_visit(public_ref):
    result = database.cancel_visit(public_ref)
    if not result.get("ok"):
        flash(result.get("error", "This token could not be cancelled."), "error")
    else:
        broadcast(result["department_id"], "cancelled", result["token_code"])
        flash("Your token has been cancelled. You can join again if you still need to be seen.", "success")
    return redirect(url_for("tracking", public_ref=public_ref))


@app.route("/api/visits/<public_ref>")
def visit_api(public_ref):
    visit = database.get_visit(public_ref)
    if not visit:
        return jsonify({"ok": False, "error": "Token not found."}), 404
    return jsonify({"ok": True, "visit": visit})


@app.route("/history")
def history():
    mobile = request.args.get("mobile", "")
    result = None
    if mobile:
        result = database.history_for_mobile(mobile)
    return render_template("history.html", mobile=mobile, result=result)


@app.route("/verify/<public_ref>")
def verify(public_ref):
    visit = database.get_visit(public_ref)
    return render_template("verify.html", visit=visit, public_ref=public_ref)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if session.get("admin_id"):
        return redirect(url_for("admin_dashboard"))
    error = None
    if request.method == "POST":
        if session.get("login_fails", 0) >= 5:
            error = "Too many attempts. Close this browser tab and try again later."
        else:
            admin = database.authenticate(
                request.form.get("username"),
                request.form.get("password"),
            )
            if not admin:
                session["login_fails"] = session.get("login_fails", 0) + 1
                error = "Those staff credentials were not recognised."
            else:
                session.clear()
                session.permanent = True
                session["admin_id"] = admin["id"]
                session["admin_name"] = admin["full_name"]
                session["admin_role"] = admin["role_label"]
                session["can_prioritize"] = admin["can_prioritize"]
                nxt = request.args.get("next") or ""
                if not nxt.startswith("/admin"):
                    nxt = url_for("admin_dashboard")
                return redirect(nxt)
    return render_template("admin_login.html", error=error, accounts=DEMO_ACCOUNTS)


@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    return render_template("admin_dashboard.html")


@app.route("/admin/analytics")
@admin_required
def admin_analytics():
    return render_template("analytics.html")


@app.route("/admin/api/overview")
@admin_required
def admin_overview():
    payload = database.admin_overview(
        request.args.get("department_id"),
        request.args.get("q"),
        request.args.get("status") or "waiting",
    )
    return jsonify(payload)


@app.route("/admin/api/tokens/<public_ref>")
@admin_required
def admin_token(public_ref):
    payload = database.token_detail(public_ref)
    if not payload:
        return jsonify({"ok": False, "error": "Token not found."}), 404
    return jsonify({"ok": True, "visit": payload})


@app.route("/admin/api/analytics")
@admin_required
def admin_analytics_data():
    return jsonify(database.analytics_data())


def _department_from_json():
    data = request.get_json(silent=True) or {}
    return data, data.get("department_id")


@app.post("/admin/api/call-next")
@admin_required
def admin_call_next():
    _data, department_id = _department_from_json()
    result = database.call_next(department_id, session["admin_id"])
    if result.get("ok"):
        broadcast(result["department_id"], "called", result.get("token_code"))
    status = 200 if result.get("ok") else 400
    return jsonify(result), status


@app.post("/admin/api/skip")
@admin_required
def admin_skip():
    _data, department_id = _department_from_json()
    result = database.skip_token(department_id, session["admin_id"])
    if result.get("ok"):
        broadcast(result["department_id"], "skipped", result.get("token_code"))
    status = 200 if result.get("ok") else 400
    return jsonify(result), status


@app.post("/admin/api/complete")
@admin_required
def admin_complete():
    _data, department_id = _department_from_json()
    result = database.complete_service(department_id, session["admin_id"])
    if result.get("ok"):
        broadcast(result["department_id"], "completed", result.get("token_code"))
    status = 200 if result.get("ok") else 400
    return jsonify(result), status


@app.post("/admin/api/priority")
@admin_required
def admin_priority():
    data = request.get_json(silent=True) or {}
    result = database.set_priority(
        data.get("public_ref"),
        session["admin_id"],
        session.get("can_prioritize", False),
    )
    if result.get("ok"):
        broadcast(result["department_id"], "priority", result.get("token_code"))
    status = 200 if result.get("ok") else 400
    return jsonify(result), status


@app.post("/admin/api/reset")
@admin_required
def admin_reset():
    data = request.get_json(silent=True) or {}
    result = database.reset_queue(
        data.get("department_id"),
        session["admin_id"],
        (data.get("confirm") or "").strip(),
    )
    if result.get("ok"):
        broadcast(result["department_id"], "reset")
    status = 200 if result.get("ok") else 400
    return jsonify(result), status


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api") or request.path.startswith("/admin/api"):
        return jsonify({"ok": False, "error": "Not found."}), 404
    return render_template("404.html"), 404


@app.errorhandler(400)
def bad_request(error):
    description = getattr(error, "description", "")
    if "CSRF" in str(description):
        if request.path.startswith("/admin/api") or request.is_json:
            return jsonify({"ok": False, "error": "The form token expired. Reload the page."}), 400
        flash("The page expired. Please try that again.", "error")
        return redirect(request.referrer or url_for("index"))
    return render_template("404.html"), 400


if __name__ == "__main__":
    socketio.run(
        app,
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False,
        allow_unsafe_werkzeug=True,
    )
