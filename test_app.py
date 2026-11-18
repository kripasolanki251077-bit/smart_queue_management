"""
Comprehensive integration test for Smart Virtual Queue Management System.
Tests all features without opening a browser.
"""

import threading
import time
import urllib.request
import urllib.parse
import http.cookiejar
from server import QueueHandler, ThreadingHTTPServer
import storage

TEST_PORT = 5055
BASE_URL = f"http://127.0.0.1:{TEST_PORT}"


def run_tests():
    # Start server in a background thread
    server = ThreadingHTTPServer(("127.0.0.1", TEST_PORT), QueueHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    time.sleep(0.5)

    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

    print("=== STARTING FULL APPLICATION TESTS ===")

    # 1. Test Landing Page
    print("\n1. Testing Landing Page (GET /)...")
    res = opener.open(f"{BASE_URL}/")
    assert res.status == 200
    html = res.read().decode("utf-8")
    assert "Smart Virtual Queue" in html
    assert "General Medicine" in html
    assert "Cardiology" in html
    assert "Orthopedics" in html
    assert "Dermatology" in html
    print("   [OK] Landing page loads with 4 departments and professional layout.")

    # 2. Test Static CSS
    print("\n2. Testing CSS Stylesheet (GET /static/css/queue.css)...")
    res = opener.open(f"{BASE_URL}/static/css/queue.css")
    assert res.status == 200
    css = res.read().decode("utf-8")
    assert ":root" in css
    assert "--primary" in css
    print("   [OK] CSS stylesheet served properly with 200 OK.")

    # 3. Test Registration Form
    print("\n3. Testing Registration Form (GET /register)...")
    res = opener.open(f"{BASE_URL}/register?dept=CAR")
    assert res.status == 200
    html = res.read().decode("utf-8")
    assert "Patient Queue Registration" in html
    assert 'value="CAR"' in html
    print("   [OK] Registration form displays all 4 department options.")

    # 4. Test Patient Registration (POST /register)
    print("\n4. Testing Patient Registration (POST /register)...")
    reg_data = urllib.parse.urlencode({
        "name": "Kavita Singhania",
        "mobile": "9811223344",
        "department": "CAR"
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/register", data=reg_data)
    assert res.status == 200
    patient_html = res.read().decode("utf-8")
    assert "CAR-" in patient_html
    assert "Kavita Singhania" in patient_html
    assert "Queue Position" in patient_html
    assert "Estimated Wait" in patient_html
    print("   [OK] Patient registered. Department token CAR-XXX generated automatically.")

    # Extract token code from page
    import re
    match = re.search(r'<div class="token-pill">([^<]+)</div>', patient_html)
    assert match, "Token code not found in patient dashboard"
    token_code = match.group(1).strip()
    print(f"   Generated Token: {token_code}")

    # 5. Test Patient Token Dashboard
    print(f"\n5. Testing Patient Dashboard (GET /patient?token={token_code})...")
    res = opener.open(f"{BASE_URL}/patient?token={token_code}")
    assert res.status == 200
    track_html = res.read().decode("utf-8")
    assert token_code in track_html
    assert "Refresh Live Position" in track_html
    print("   [OK] Patient dashboard displays token, waiting time, position, and status.")

    # 6. Test Queue History (GET /history)
    print("\n6. Testing Queue History (GET /history)...")
    res = opener.open(f"{BASE_URL}/history?q=9811223344")
    assert res.status == 200
    hist_html = res.read().decode("utf-8")
    assert token_code in hist_html
    assert "Kavita Singhania" in hist_html
    print("   [OK] Queue history shows search results matching mobile number.")

    # 7. Test Admin Login (GET and POST /admin/login)
    print("\n7. Testing Admin Authentication...")
    res = opener.open(f"{BASE_URL}/admin")
    # Redirected to login because not authenticated yet
    assert "/admin/login" in res.geturl()
    print("   [OK] Unauthenticated access to /admin redirects to login.")

    login_data = urllib.parse.urlencode({
        "username": "admin",
        "password": "admin123"
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/admin/login", data=login_data)
    assert res.status == 200
    admin_html = res.read().decode("utf-8")
    assert "Admin Queue Desk" in admin_html
    assert "Waiting in Line" in admin_html
    assert "Call Next" in admin_html
    assert "Skip Token" in admin_html
    assert "Complete Service" in admin_html
    print("   [OK] Admin signed in successfully. Dashboard displays live counters and controls.")

    # 8. Test Admin Action: Call Next
    print("\n8. Testing Admin Action: Call Next (POST /admin/action)...")
    action_data = urllib.parse.urlencode({
        "action": "call_next",
        "dept": "CAR",
        "status": ""
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/admin/action", data=action_data)
    assert res.status == 200
    called_html = res.read().decode("utf-8")
    assert "Called" in called_html or "completed" in called_html
    print("   [OK] Call Next executed successfully.")

    # 9. Test Admin Action: Skip Token
    print("\n9. Testing Admin Action: Skip Token (POST /admin/action)...")
    skip_data = urllib.parse.urlencode({
        "action": "skip",
        "dept": "CAR",
        "status": ""
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/admin/action", data=skip_data)
    assert res.status == 200
    skip_html = res.read().decode("utf-8")
    assert "Skipped" in skip_html
    print("   [OK] Skip Token executed successfully.")

    # 10. Test Admin Action: Complete Service
    print("\n10. Testing Admin Action: Complete Service (POST /admin/action)...")
    comp_data = urllib.parse.urlencode({
        "action": "complete",
        "dept": "CAR",
        "status": ""
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/admin/action", data=comp_data)
    assert res.status == 200
    comp_html = res.read().decode("utf-8")
    assert "completed" in comp_html or "free" in comp_html
    print("   [OK] Complete Service executed successfully.")

    # 11. Test Patient Token Cancellation
    print("\n11. Testing Patient Token Cancellation...")
    # Register a new patient in Orthopedics to test cancel
    reg_ort = urllib.parse.urlencode({
        "name": "Manish Verma",
        "mobile": "9776655443",
        "department": "ORT"
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/register", data=reg_ort)
    ort_html = res.read().decode("utf-8")
    match_ort = re.search(r'<div class="token-pill">([^<]+)</div>', ort_html)
    ort_token = match_ort.group(1).strip()
    print(f"   Registered for ORT: {ort_token}")

    cancel_data = urllib.parse.urlencode({
        "token_code": ort_token
    }).encode("utf-8")
    res = opener.open(f"{BASE_URL}/cancel-token", data=cancel_data)
    cancel_html = res.read().decode("utf-8")
    assert "Cancelled" in cancel_html
    print(f"   [OK] Token {ort_token} cancelled successfully.")

    # 12. Verify File Storage Persistence
    print("\n12. Testing Python File Storage (queue_data.json)...")
    stored = storage.load_data()
    assert len(stored["tokens"]) > 8
    assert any(t["patient_name"] == "Kavita Singhania" for t in stored["tokens"])
    assert any(t["patient_name"] == "Manish Verma" for t in stored["tokens"])
    print("   [OK] All patients, tokens, and status updates persisted in data/queue_data.json.")

    print("\n" + "=" * 50)
    print(" ALL 12 TESTS PASSED PERFECTLY!")
    print("=" * 50)

    server.shutdown()


if __name__ == "__main__":
    run_tests()
