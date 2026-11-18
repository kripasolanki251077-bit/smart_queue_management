"""
Smart Virtual Queue Management System.
Pure Python Web Server (No Flask, No JavaScript, No External Database).
100% Pure English throughout the entire application.
Uses Python standard library (http.server, urllib.parse, http.cookies, json).
"""

import http.cookies
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlparse

import storage

PORT = 5000
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")


def escape_html(text):
    """Sanitizes user input for safe HTML rendering."""
    if text is None:
        return ""
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def render_base_template(title, content, active_nav="home", meta_refresh=None):
    """Wraps page content in a clean, professional healthcare blue-and-white layout."""
    refresh_tag = f'<meta http-equiv="refresh" content="{meta_refresh}">' if meta_refresh else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape_html(title)} | Smart Virtual Queue System</title>
  {refresh_tag}
  <link rel="stylesheet" href="/static/css/queue.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="/">
        <div class="brand-icon">+</div>
        <div class="brand-text">
          <strong>Smart Virtual Queue</strong>
          <small>Outpatient Healthcare Portal</small>
        </div>
      </a>
      <nav class="main-nav">
        <a class="nav-link {'active' if active_nav == 'home' else ''}" href="/">Home</a>
        <a class="nav-link {'active' if active_nav == 'register' else ''}" href="/register">Register Patient</a>
        <a class="nav-link {'active' if active_nav == 'patient' else ''}" href="/patient">My Token</a>
        <a class="nav-link {'active' if active_nav == 'history' else ''}" href="/history">Queue History</a>
        <a class="btn btn-primary btn-sm {'active' if active_nav == 'admin' else ''}" href="/admin">Admin Desk</a>
      </nav>
    </div>
  </header>

  <main>
    {content}
  </main>

  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="footer-col">
        <h4>Smart Virtual Queue Management System</h4>
        <p>A digital outpatient queuing solution designed for modern hospitals and healthcare centers. Reduces corridor congestion, manages wait times transparently, and provides automated department-wise tokens.</p>
      </div>
      <div class="footer-col">
        <h4>Specialties</h4>
        <ul class="footer-links">
          <li><a href="/register?dept=GEN">General Medicine</a></li>
          <li><a href="/register?dept=CAR">Cardiology</a></li>
          <li><a href="/register?dept=ORT">Orthopedics</a></li>
          <li><a href="/register?dept=DER">Dermatology</a></li>
        </ul>
      </div>
      <div class="footer-col">
        <h4>Staff &amp; Desk</h4>
        <ul class="footer-links">
          <li><a href="/admin">Admin Dashboard</a></li>
          <li><a href="/history">Queue Records</a></li>
          <li><a href="/patient">Patient Tracker</a></li>
        </ul>
      </div>
    </div>
    <div class="container footer-bottom">
      &copy; Smart Virtual Queue Management System &bull; 100% Pure Python &bull; HTML &amp; CSS
    </div>
  </footer>
</body>
</html>"""


class QueueHandler(BaseHTTPRequestHandler):
    """Request handler supporting pure Python HTTP server."""

    def is_admin_logged_in(self):
        """Checks admin cookie."""
        cookie_header = self.headers.get("Cookie")
        if not cookie_header:
            return False
        cookies = http.cookies.SimpleCookie(cookie_header)
        auth = cookies.get("admin_auth")
        return bool(auth and auth.value == "1")

    def send_html(self, content, status=200, extra_headers=None):
        """Sends an HTML response with UTF-8 encoding."""
        encoded = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(encoded)

    def redirect(self, location, cookies_to_set=None):
        """Sends a 303 See Other redirect."""
        self.send_response(303)
        self.send_header("Location", location)
        if cookies_to_set:
            for cookie in cookies_to_set:
                self.send_header("Set-Cookie", cookie)
        self.end_headers()

    def parse_post_data(self):
        """Extracts and parses application/x-www-form-urlencoded POST data."""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0:
            return {}
        post_bytes = self.rfile.read(content_length)
        parsed = parse_qs(post_bytes.decode("utf-8"))
        return {k: v[0] if len(v) == 1 else v for k, v in parsed.items()}

    def serve_static(self, file_path):
        """Serves static files (CSS, images) with proper content types."""
        clean_path = os.path.normpath(file_path).lstrip("/\\")
        abs_path = os.path.abspath(os.path.join(STATIC_DIR, clean_path))

        if not abs_path.startswith(STATIC_DIR) or not os.path.exists(abs_path) or os.path.isdir(abs_path):
            self.send_html("<h1>404 Not Found</h1><p>Static asset not found.</p>", status=404)
            return

        mime_type, _ = mimetypes.guess_type(abs_path)
        if not mime_type:
            mime_type = "application/octet-stream"

        with open(abs_path, "rb") as f:
            content = f.read()

        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "public, max-age=3600")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        """Routes GET requests."""
        url_parts = urlparse(self.path)
        path = url_parts.path
        query = parse_qs(url_parts.query)

        if path.startswith("/static/"):
            relative_path = path[len("/static/") :]
            self.serve_static(relative_path)
            return

        if path == "/":
            self.handle_home()
        elif path == "/register":
            self.handle_register_form(query)
        elif path == "/patient":
            self.handle_patient_dashboard(query)
        elif path == "/history":
            self.handle_history(query)
        elif path == "/admin/login":
            self.handle_admin_login(query)
        elif path == "/admin/logout":
            self.handle_admin_logout()
        elif path == "/admin":
            self.handle_admin_dashboard(query)
        else:
            self.send_html(
                render_base_template(
                    "Page Not Found",
                    """<div class="container section text-center" style="text-align: center; padding: 60px 0;">
                        <h1 class="hero-title">404 - Page Not Found</h1>
                        <p class="hero-subtitle">The page you are looking for does not exist.</p>
                        <a href="/" class="btn btn-primary">Return to Home</a>
                      </div>""",
                ),
                status=404,
            )

    def do_POST(self):
        """Routes POST requests."""
        url_parts = urlparse(self.path)
        path = url_parts.path

        if path == "/register":
            self.handle_register_submit()
        elif path == "/cancel-token":
            self.handle_cancel_token()
        elif path == "/admin/login":
            self.handle_admin_login_submit()
        elif path == "/admin/action":
            self.handle_admin_action()
        else:
            self.send_html("<h1>404 Not Found</h1>", status=404)

    # =========================================================================
    # Page Handlers
    # =========================================================================

    def handle_home(self):
        """Renders the professional blue-and-white landing page."""
        departments = storage.get_department_summary()

        cards_html = ""
        for dept in departments:
            cards_html += f"""
            <div class="dept-card">
              <div>
                <span class="dept-code-badge">{escape_html(dept['code'])}</span>
                <h3 class="dept-card-name">{escape_html(dept['name'])}</h3>
                <p class="dept-card-desc">{escape_html(dept['description'])}</p>
                <div class="dept-meta">
                  <div class="dept-meta-row">
                    <span class="dept-meta-label">Doctor</span>
                    <span class="dept-meta-value">{escape_html(dept['doctor'])}</span>
                  </div>
                  <div class="dept-meta-row">
                    <span class="dept-meta-label">Location</span>
                    <span class="dept-meta-value">{escape_html(dept['room'])}</span>
                  </div>
                  <div class="dept-meta-row">
                    <span class="dept-meta-label">Now Serving</span>
                    <span class="dept-meta-value highlight">{escape_html(dept['now_serving'])}</span>
                  </div>
                  <div class="dept-meta-row">
                    <span class="dept-meta-label">In Waiting</span>
                    <span class="dept-meta-value">{dept['waiting']} patient(s)</span>
                  </div>
                  <div class="dept-meta-row">
                    <span class="dept-meta-label">Est. Wait</span>
                    <span class="dept-meta-value">{dept['current_wait']} min</span>
                  </div>
                </div>
              </div>
              <a href="/register?dept={escape_html(dept['code'])}" class="btn btn-secondary btn-block">Take Token &rarr;</a>
            </div>
            """

        content = f"""
        <section class="hero">
          <div class="container hero-content">
            <span class="hero-badge">&#10003; Live Hospital Queue Management</span>
            <h1 class="hero-title">Hold Your Place in Line Without Waiting in Crowds.</h1>
            <p class="hero-subtitle">Get an instant digital token for your department from your phone or kiosk. Monitor live queue position and estimated waiting time in real time.</p>
            <div class="hero-actions">
              <a href="/register" class="btn btn-primary btn-lg">Join Queue / Take Token &rarr;</a>
              <a href="/patient" class="btn btn-secondary btn-lg">Track Existing Token</a>
            </div>
          </div>
        </section>

        <section class="section">
          <div class="container">
            <div class="section-head">
              <h2 class="section-title">Specialty Departments</h2>
              <p class="section-desc">Each medical specialty manages its own dedicated virtual line. Choose your clinic below to register.</p>
            </div>
            <div class="dept-grid">
              {cards_html}
            </div>
          </div>
        </section>

        <section class="section" style="background: var(--surface); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border);">
          <div class="container">
            <div class="section-head">
              <h2 class="section-title">How the Virtual Queue Works</h2>
              <p class="section-desc">Three simple steps to visit your doctor without sitting in crowded waiting halls.</p>
            </div>
            <div class="features-grid">
              <div class="feature-box">
                <div class="feature-num">1</div>
                <h3 class="feature-title">Register Patient Details</h3>
                <p class="feature-desc">Enter your full name and 10-digit mobile number, then select the department you wish to visit.</p>
              </div>
              <div class="feature-box">
                <div class="feature-num">2</div>
                <h3 class="feature-title">Get Digital Token</h3>
                <p class="feature-desc">Receive a department-specific token number (e.g. CAR-002) along with live queue count and wait time.</p>
              </div>
              <div class="feature-box">
                <div class="feature-num">3</div>
                <h3 class="feature-title">Walk In When Called</h3>
                <p class="feature-desc">Relax comfortably. Keep your tracker open and walk to the designated consultation room when your token is called.</p>
              </div>
            </div>
          </div>
        </section>
        """
        self.send_html(render_base_template("Home", content, active_nav="home"))

    def handle_register_form(self, query, error_msg=None, prefill=None):
        """Renders the patient registration form."""
        prefill = prefill or {}
        selected_dept = (prefill.get("department_code") or query.get("dept", ["GEN"])[0]).upper()

        alert_html = f'<div class="alert alert-danger">{escape_html(error_msg)}</div>' if error_msg else ""

        departments = storage.get_departments()
        dept_radios = ""
        for d in departments:
            checked = "checked" if d["code"] == selected_dept else ""
            dept_radios += f"""
            <label class="radio-card">
              <input type="radio" name="department" value="{escape_html(d['code'])}" {checked} required>
              <div class="radio-card-content">
                <div class="radio-card-title">{escape_html(d['name'])} ({escape_html(d['code'])})</div>
                <div class="radio-card-desc">{escape_html(d['room'])} &bull; Avg ~{d['avg_minutes']} min/visit</div>
              </div>
            </label>
            """

        content = f"""
        <div class="container container-narrow" style="padding: 40px 20px;">
          <div class="card">
            <div class="card-header">
              <h1 class="card-title">Patient Queue Registration</h1>
              <p class="card-subtitle">Fill in the details below to receive your department-wise queue token.</p>
            </div>

            {alert_html}

            <form method="POST" action="/register">
              <div class="form-group">
                <label class="form-label" for="name">Patient Full Name <small>(Letters and spaces)</small></label>
                <input class="form-input" type="text" id="name" name="name" placeholder="e.g. Rahul Sharma" value="{escape_html(prefill.get('name', ''))}" required maxlength="70" autocomplete="name">
              </div>

              <div class="form-group">
                <label class="form-label" for="mobile">Mobile Number <small>(10 digits)</small></label>
                <input class="form-input" type="tel" id="mobile" name="mobile" placeholder="e.g. 9876543210" value="{escape_html(prefill.get('mobile', ''))}" required maxlength="12" autocomplete="tel">
              </div>

              <div class="form-group">
                <label class="form-label">Select Department</label>
                <div class="radio-group">
                  {dept_radios}
                </div>
              </div>

              <button type="submit" class="btn btn-primary btn-lg btn-block">Generate Token &amp; Join Queue &rarr;</button>
            </form>
          </div>
        </div>
        """
        self.send_html(render_base_template("Patient Registration", content, active_nav="register"))

    def handle_register_submit(self):
        """Processes registration form submission."""
        data = self.parse_post_data()
        name = data.get("name", "").strip()
        mobile = data.get("mobile", "").strip()
        dept_code = data.get("department", "").strip()

        token, err = storage.register_patient(name, mobile, dept_code)
        if not token:
            self.handle_register_form({}, error_msg=err, prefill={"name": name, "mobile": mobile, "department_code": dept_code})
            return

        notice = quote(err) if err else ""
        redirect_url = f"/patient?token={token['token_code']}"
        if notice:
            redirect_url += f"&notice={notice}"
        self.redirect(redirect_url)

    def handle_patient_dashboard(self, query):
        """Displays patient token details, position, and wait time."""
        token_code = query.get("token", [""])[0].strip()
        mobile_lookup = query.get("mobile", [""])[0].strip()
        notice = query.get("notice", [""])[0].strip()

        token = None
        if token_code:
            token = storage.get_token_details(token_code)
        elif mobile_lookup:
            history = storage.get_queue_history(mobile_lookup)
            if history:
                token = storage.get_token_details(history[0]["token_code"])

        if not token:
            error_banner = (
                f'<div class="alert alert-warning">Token "{escape_html(token_code or mobile_lookup)}" was not found. Please check and try again.</div>'
                if (token_code or mobile_lookup)
                else ""
            )

            content = f"""
            <div class="container container-narrow patient-dashboard">
              <div class="card">
                <div class="card-header">
                  <h1 class="card-title">Patient Token Tracking</h1>
                  <p class="card-subtitle">Enter your Token Number or Registered Mobile Number to view your live queue position.</p>
                </div>
                {error_banner}
                <form method="GET" action="/patient">
                  <div class="form-group">
                    <label class="form-label" for="token">Token Number</label>
                    <input class="form-input" type="text" id="token" name="token" placeholder="e.g. CAR-002 or GEN-001" style="text-transform: uppercase;">
                  </div>
                  <div style="text-align: center; margin: 12px 0; color: var(--text-light); font-weight: 600;">— OR —</div>
                  <div class="form-group">
                    <label class="form-label" for="mobile">Mobile Number</label>
                    <input class="form-input" type="tel" id="mobile" name="mobile" placeholder="10-digit registered mobile number">
                  </div>
                  <button type="submit" class="btn btn-primary btn-block">Search &amp; Track Token &rarr;</button>
                </form>
                <div style="margin-top: 24px; text-align: center; border-top: 1px solid var(--border); padding-top: 16px;">
                  <p style="font-size: 0.9rem; color: var(--text-muted);">Don't have a token yet?</p>
                  <a href="/register" class="btn btn-secondary btn-sm" style="margin-top: 8px;">Register for a New Token</a>
                </div>
              </div>
            </div>
            """
            self.send_html(render_base_template("Track Token", content, active_nav="patient"))
            return

        status = token["status"]
        status_class = f"status-{status.lower()}"

        notice_html = f'<div class="alert alert-info">{escape_html(notice)}</div>' if notice else ""

        serving_callout = ""
        if status == "Serving":
            serving_callout = f"""
            <div class="callout-serving">
              <h3>&#128227; Attention {escape_html(token['patient_name'])}: It is Your Turn!</h3>
              <p>Your token <strong>{escape_html(token['token_code'])}</strong> is now called. Please proceed immediately to <strong>{escape_html(token['room'])}</strong> for your consultation with <strong>{escape_html(token['doctor'])}</strong>.</p>
            </div>
            """

        cancel_button_html = ""
        if token["can_cancel"]:
            cancel_button_html = f"""
            <form method="POST" action="/cancel-token" style="margin-top: 16px;">
              <input type="hidden" name="token_code" value="{escape_html(token['token_code'])}">
              <button type="submit" class="btn btn-danger btn-sm" onclick="return confirm('Are you sure you want to cancel your token? You will lose your position in line.');">
                Cancel My Token
              </button>
            </form>
            """

        content = f"""
        <div class="container container-narrow patient-dashboard">
          {notice_html}
          {serving_callout}

          <div class="token-hero">
            <span class="status-badge {status_class}">
              {status}
            </span>

            <div>
              <div class="token-pill">{escape_html(token['token_code'])}</div>
            </div>

            <h2 style="color: var(--primary-deep); font-size: 1.4rem; margin-bottom: 4px;">{escape_html(token['department_name'])}</h2>
            <p style="color: var(--text-muted); font-size: 0.95rem;">{escape_html(token['doctor'])} &bull; {escape_html(token['room'])}</p>

            <div class="metrics-row">
              <div class="metric-card">
                <span class="metric-label">Queue Position</span>
                <span class="metric-value">{'#' + str(token['queue_position']) if token['queue_position'] > 0 else 'Now'}</span>
              </div>
              <div class="metric-card">
                <span class="metric-label">Patients Ahead</span>
                <span class="metric-value">{token['people_ahead']}</span>
              </div>
              <div class="metric-card">
                <span class="metric-label">Estimated Wait</span>
                <span class="metric-value time">~{token['estimated_wait']} min</span>
              </div>
            </div>

            <dl class="details-list">
              <div class="details-row">
                <dt>Patient Name</dt>
                <dd>{escape_html(token['patient_name'])}</dd>
              </div>
              <div class="details-row">
                <dt>Contact Mobile</dt>
                <dd>******{escape_html(token['mobile'][-4:])}</dd>
              </div>
              <div class="details-row">
                <dt>Now Serving at Desk</dt>
                <dd style="font-family: var(--mono); color: var(--primary);">{escape_html(token['now_serving'])}</dd>
              </div>
              <div class="details-row">
                <dt>Token Issued</dt>
                <dd>{escape_html(token['joined_at'])}</dd>
              </div>
              <div class="details-row">
                <dt>Status</dt>
                <dd><span class="status-badge {status_class}">{status}</span></dd>
              </div>
            </dl>

            <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap;">
              <a href="/patient?token={escape_html(token['token_code'])}" class="btn btn-primary">
                &#8635; Refresh Live Position
              </a>
              <a href="/register" class="btn btn-secondary">
                Register Another Patient
              </a>
            </div>

            {cancel_button_html}

            <p style="font-size: 0.82rem; color: var(--text-light); margin-top: 20px;">
              &#9432; This page automatically updates every 25 seconds. Keep this tab open on your phone or device.
            </p>
          </div>
        </div>
        """
        self.send_html(
            render_base_template(
                f"Token {token['token_code']} - {token['department_name']}",
                content,
                active_nav="patient",
                meta_refresh=25 if status == "Waiting" else None,
            )
        )

    def handle_cancel_token(self):
        """Handles cancelling a waiting token."""
        data = self.parse_post_data()
        token_code = data.get("token_code", "").strip()

        ok, msg = storage.cancel_token(token_code)
        self.redirect(f"/patient?token={token_code}&notice={quote(msg)}")

    def handle_history(self, query):
        """Renders queue history and search."""
        search_query = query.get("q", [""])[0].strip()
        results = storage.get_queue_history(search_query)

        rows_html = ""
        if results:
            for r in results:
                st = r["status"]
                st_class = f"status-{st.lower()}"
                rows_html += f"""
                <tr>
                  <td><a class="table-token-code" href="/patient?token={escape_html(r['token_code'])}">{escape_html(r['token_code'])}</a></td>
                  <td><strong>{escape_html(r['patient_name'])}</strong></td>
                  <td>******{escape_html(r['mobile'][-4:])}</td>
                  <td>{escape_html(r['department_name'])}</td>
                  <td>{escape_html(r['joined_at'])}</td>
                  <td><span class="status-badge {st_class}">{st}</span></td>
                  <td><a href="/patient?token={escape_html(r['token_code'])}" class="btn btn-secondary btn-sm">View Token &rarr;</a></td>
                </tr>
                """
        else:
            rows_html = """<tr><td colspan="7" style="text-align: center; padding: 32px; color: var(--text-muted);">No records found matching your search.</td></tr>"""

        content = f"""
        <div class="container section">
          <div class="card-header">
            <h1 class="card-title">Queue History &amp; Records</h1>
            <p class="card-subtitle">Search previous and today's outpatient tokens by patient mobile number or token code.</p>
          </div>

          <form class="search-form" method="GET" action="/history">
            <input class="form-input search-input" type="search" name="q" placeholder="Search by mobile number, token code (e.g. CAR-001), or patient name..." value="{escape_html(search_query)}">
            <button type="submit" class="btn btn-primary">Search</button>
            {f'<a href="/history" class="btn btn-secondary">Clear</a>' if search_query else ''}
          </form>

          <div class="table-responsive">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Token</th>
                  <th>Patient Name</th>
                  <th>Mobile</th>
                  <th>Department</th>
                  <th>Time Joined</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {rows_html}
              </tbody>
            </table>
          </div>
        </div>
        """
        self.send_html(render_base_template("Queue History", content, active_nav="history"))

    def handle_admin_login(self, query):
        """Renders the simple admin login form."""
        if self.is_admin_logged_in():
            self.redirect("/admin")
            return

        error_msg = query.get("error", [""])[0]
        alert_html = f'<div class="alert alert-danger">{escape_html(error_msg)}</div>' if error_msg else ""

        content = f"""
        <div class="container container-narrow" style="padding: 60px 20px;">
          <div class="card">
            <div class="card-header text-center" style="text-align: center;">
              <h1 class="card-title">&#128272; Admin Desk Sign In</h1>
              <p class="card-subtitle">Sign in to manage queues, call next patients, and review hospital analytics.</p>
            </div>

            {alert_html}

            <form method="POST" action="/admin/login">
              <div class="form-group">
                <label class="form-label" for="username">Username</label>
                <input class="form-input" type="text" id="username" name="username" value="admin" required autocomplete="username">
              </div>

              <div class="form-group">
                <label class="form-label" for="password">Password</label>
                <input class="form-input" type="password" id="password" name="password" value="admin123" required autocomplete="current-password">
              </div>

              <button type="submit" class="btn btn-primary btn-lg btn-block">Enter Admin Dashboard &rarr;</button>
            </form>

            <div style="background: var(--surface-alt); border-radius: var(--radius-sm); padding: 14px; margin-top: 24px; font-size: 0.88rem; color: var(--text-muted);">
              <strong>Demo Administrator Credentials:</strong><br>
              Username: <code style="font-family: var(--mono); color: var(--primary-dark);">admin</code> &bull; Password: <code style="font-family: var(--mono); color: var(--primary-dark);">admin123</code>
            </div>
          </div>
        </div>
        """
        self.send_html(render_base_template("Admin Sign In", content, active_nav="admin"))

    def handle_admin_login_submit(self):
        """Authenticates admin credentials."""
        data = self.parse_post_data()
        username = data.get("username", "")
        password = data.get("password", "")

        if storage.verify_admin(username, password):
            cookie = "admin_auth=1; Path=/; HttpOnly; SameSite=Lax"
            self.redirect("/admin", cookies_to_set=[cookie])
        else:
            self.redirect(f"/admin/login?error={quote('Invalid username or password. Please try again.')}")

    def handle_admin_logout(self):
        """Clears admin session cookie."""
        cookie = "admin_auth=0; Path=/; Max-Age=0; HttpOnly; SameSite=Lax"
        self.redirect("/admin/login", cookies_to_set=[cookie])

    def handle_admin_dashboard(self, query):
        """Renders the comprehensive admin queue desk."""
        if not self.is_admin_logged_in():
            self.redirect("/admin/login")
            return

        selected_dept = query.get("dept", [""])[0].strip()
        status_filter = query.get("status", [""])[0].strip()
        search_query = query.get("q", [""])[0].strip()
        msg = query.get("msg", [""])[0].strip()

        dashboard = storage.get_admin_dashboard_data(selected_dept, status_filter, search_query)
        stats = dashboard["stats"]
        currently_serving = dashboard["currently_serving"]

        msg_html = f'<div class="alert alert-success">{escape_html(msg)}</div>' if msg else ""

        dept_tabs_html = f"""
        <a class="dept-tab {'active' if not selected_dept else ''}" href="/admin?dept=&status={escape_html(status_filter)}">All Departments</a>
        """
        for d in dashboard["departments"]:
            is_active = "active" if d["code"] == selected_dept else ""
            dept_tabs_html += f"""
            <a class="dept-tab {is_active}" href="/admin?dept={escape_html(d['code'])}&status={escape_html(status_filter)}">{escape_html(d['name'])} ({escape_html(d['code'])})</a>
            """

        active_dept_obj = storage.get_department_by_code(selected_dept) if selected_dept else None
        active_dept_name = active_dept_obj["name"] if active_dept_obj else "All Departments"

        if currently_serving:
            serving_box = f"""
            <div>
              <span class="counter-badge">Currently at Desk ({escape_html(currently_serving['department_code'])})</span>
              <div class="counter-token">{escape_html(currently_serving['token_code'])}</div>
              <div class="counter-patient">&#128100; {escape_html(currently_serving['patient_name'])} (******{escape_html(currently_serving['mobile'][-4:])})</div>
              <div style="font-size: 0.88rem; color: var(--text-light); margin-top: 4px;">Called at: {escape_html(currently_serving.get('called_at', ''))}</div>
            </div>
            """
        else:
            serving_box = f"""
            <div>
              <span class="counter-badge">Counter Status</span>
              <div class="counter-token" style="font-size: 2.2rem; color: var(--text-light);">Free / Available</div>
              <p style="color: var(--text-muted);">No patient is currently at the desk for this view.</p>
            </div>
            """

        target_action_dept = selected_dept or "GEN"

        counter_actions_html = f"""
        <div class="counter-actions">
          <form method="POST" action="/admin/action" style="display: inline;">
            <input type="hidden" name="action" value="call_next">
            <input type="hidden" name="dept" value="{escape_html(target_action_dept)}">
            <input type="hidden" name="status" value="{escape_html(status_filter)}">
            <button type="submit" class="btn btn-success btn-lg">&#9654; Call Next</button>
          </form>

          <form method="POST" action="/admin/action" style="display: inline;">
            <input type="hidden" name="action" value="skip">
            <input type="hidden" name="dept" value="{escape_html(target_action_dept)}">
            <input type="hidden" name="status" value="{escape_html(status_filter)}">
            <button type="submit" class="btn btn-warning btn-lg">&#9197; Skip Token</button>
          </form>

          <form method="POST" action="/admin/action" style="display: inline;">
            <input type="hidden" name="action" value="complete">
            <input type="hidden" name="dept" value="{escape_html(target_action_dept)}">
            <input type="hidden" name="status" value="{escape_html(status_filter)}">
            <button type="submit" class="btn btn-primary btn-lg">&#10003; Complete Service</button>
          </form>
        </div>
        """

        table_rows_html = ""
        for t in dashboard["tokens"]:
            st = t["status"]
            st_class = f"status-{st.lower()}"
            table_rows_html += f"""
            <tr>
              <td><a class="table-token-code" href="/patient?token={escape_html(t['token_code'])}">{escape_html(t['token_code'])}</a></td>
              <td><strong>{escape_html(t['patient_name'])}</strong></td>
              <td>******{escape_html(t['mobile'][-4:])}</td>
              <td>{escape_html(t['department_name'])}</td>
              <td>{escape_html(t['joined_at'])}</td>
              <td><span class="status-badge {st_class}">{st}</span></td>
              <td>
                <a href="/patient?token={escape_html(t['token_code'])}" class="btn btn-secondary btn-sm" target="_blank">Patient View &nearr;</a>
              </td>
            </tr>
            """

        if not dashboard["tokens"]:
            table_rows_html = """<tr><td colspan="7" style="text-align: center; padding: 32px; color: var(--text-muted);">No queue tokens match this view.</td></tr>"""

        content = f"""
        <div class="admin-header">
          <div class="container admin-header-inner">
            <div class="admin-title">
              <h1>Admin Queue Desk</h1>
              <p>Operator: Dr. Administrator &bull; Department Controls &bull; Live Queue Feeds</p>
            </div>
            <div>
              <a href="/admin/logout" class="btn btn-secondary btn-sm" style="color: var(--primary-deep); font-weight: 700;">Sign Out</a>
            </div>
          </div>
        </div>

        <div class="container" style="padding-top: 24px; padding-bottom: 48px;">
          {msg_html}

          <!-- KPI Summary Row -->
          <div class="kpi-grid">
            <div class="kpi-card">
              <div class="kpi-card-title">Registered Patients</div>
              <div class="kpi-card-num">{stats['registered']}</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-card-title">Waiting in Line</div>
              <div class="kpi-card-num" style="color: var(--warning-text);">{stats['waiting']}</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-card-title">Being Served Now</div>
              <div class="kpi-card-num" style="color: var(--success-text);">{stats['serving']}</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-card-title">Completed Today</div>
              <div class="kpi-card-num" style="color: var(--info-text);">{stats['completed']}</div>
            </div>
            <div class="kpi-card">
              <div class="kpi-card-title">Skipped Tokens</div>
              <div class="kpi-card-num" style="color: var(--text-light);">{stats['skipped']}</div>
            </div>
          </div>

          <!-- Counter Actions Screen -->
          <div class="counter-panel">
            <div class="counter-screen">
              {serving_box}
              {counter_actions_html}
            </div>

            <div class="card" style="display: flex; flex-direction: column; justify-content: space-between;">
              <div>
                <h3 style="color: var(--primary-deep); font-size: 1.15rem; margin-bottom: 8px;">Desk Operator Instructions</h3>
                <p style="font-size: 0.9rem; color: var(--text-muted); line-height: 1.6;">
                  &bull; <strong>Call Next:</strong> Finishes any consultation currently at desk, then calls the next waiting patient in {escape_html(target_action_dept)}.<br>
                  &bull; <strong>Skip Token:</strong> If patient is absent when called, moves them to Skipped and calls next.<br>
                  &bull; <strong>Complete Service:</strong> Marks visit done and frees the consultation room.
                </p>
              </div>
              <div style="margin-top: 16px; padding-top: 12px; border-top: 1px solid var(--border); font-size: 0.85rem; color: var(--text-light);">
                Active Control: <strong>{escape_html(active_dept_name)}</strong>
              </div>
            </div>
          </div>

          <!-- Filter & Queue Table -->
          <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 20px;">
              <div>
                <h2 style="font-size: 1.25rem; font-weight: 700; color: var(--primary-deep);">Department Queue Records</h2>
                <p style="font-size: 0.9rem; color: var(--text-muted);">Manage real-time outpatient tokens for each specialty.</p>
              </div>
              <form method="GET" action="/admin" style="display: flex; gap: 8px;">
                <input type="hidden" name="dept" value="{escape_html(selected_dept)}">
                <input class="form-input" style="padding: 6px 12px; font-size: 0.9rem; width: 220px;" type="search" name="q" placeholder="Search patient/token..." value="{escape_html(search_query)}">
                <button type="submit" class="btn btn-primary btn-sm">Filter</button>
              </form>
            </div>

            <!-- Department Switcher Tabs -->
            <div class="dept-selector-bar">
              {dept_tabs_html}
            </div>

            <div class="table-responsive">
              <table class="data-table">
                <thead>
                  <tr>
                    <th>Token</th>
                    <th>Patient Name</th>
                    <th>Mobile</th>
                    <th>Department</th>
                    <th>Joined At</th>
                    <th>Status</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {table_rows_html}
                </tbody>
              </table>
            </div>
          </div>
        </div>
        """
        self.send_html(render_base_template("Admin Queue Desk", content, active_nav="admin"))

    def handle_admin_action(self):
        """Processes Call Next, Skip, and Complete Service actions."""
        if not self.is_admin_logged_in():
            self.redirect("/admin/login")
            return

        data = self.parse_post_data()
        action = data.get("action", "").strip()
        dept_code = data.get("dept", "GEN").strip()
        status_filter = data.get("status", "").strip()

        ok, msg = False, "Unknown action."
        if action == "call_next":
            ok, msg = storage.call_next(dept_code)
        elif action == "skip":
            ok, msg = storage.skip_token(dept_code)
        elif action == "complete":
            ok, msg = storage.complete_service(dept_code)

        redirect_url = f"/admin?dept={quote(dept_code)}&status={quote(status_filter)}&msg={quote(msg)}"
        self.redirect(redirect_url)


def run_server(port=PORT):
    """Starts the ThreadingHTTPServer."""
    storage.load_data()
    server_address = ("127.0.0.1", port)
    httpd = ThreadingHTTPServer(server_address, QueueHandler)
    print("=" * 70)
    print(" Smart Virtual Queue Management System")
    print(" Pure Python Web Server (No Flask, No JavaScript, No External DB)")
    print(f" Server running at: http://127.0.0.1:{port}")
    print(" Admin Credentials: username 'admin', password 'admin123'")
    print("=" * 70)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
        httpd.server_close()


if __name__ == "__main__":
    port = PORT
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
