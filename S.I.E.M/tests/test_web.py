import tempfile
import unittest
import re
from datetime import datetime
from pathlib import Path

from flask.testing import FlaskClient
from werkzeug.security import generate_password_hash
from siem.store import EventStore
from siem.web import APP_NAME, create_app, load_credentials
from siem.limiter import LoginLimiter

HASH = generate_password_hash("correct horse")

def make_app(base: Path, limiter: LoginLimiter | None = None):
    return create_app(
        base / "siem.db",
        base / "alerts.jsonl",
        admin_user="analyst",
        admin_hash=HASH,
        secret_key="test-only-key",
        limiter=limiter,
    )

def get_token(client) -> str:
    page = client.get('/login').get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)


def sign_in(client, username = "analyst", password = "correct horse"):
    return client.post(
        "/login", data = {
            "username": username,
            "password": password,
            "csrf_token": get_token(client),
        }
    )

def logged_in_client(base: Path):
    client = make_app(base).test_client()
    sign_in(client)
    return client

class TestWeb(unittest.TestCase):
    def test_hostile_username_is_escaped(self) -> None:
        event = {
            "timestamp": datetime(2026, 11, 26, 3, 14, 7),
            "host": "web01",
            "username": "<script>alert(1)</script>",
            "source_ip": "203.0.113.9",
            "port": 22,
        }
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            EventStore(base / "siem.db").save([event])
            client = logged_in_client(base)
            response = client.get("/")
            body = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("<script>alert(1)</script>", body)
        self.assertIn("&lt;script&gt;", body)

    def test_stylesheet_is_linked_and_served(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            client = logged_in_client(base)
            page = client.get("/").get_data(as_text=True)
            css = client.get("/static/style.css")
        self.assertIn("/static/style.css", page)
        self.assertEqual(css.status_code, 200)

    def test_security_headers_are_set(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            client = logged_in_client(base)
            response = client.get("/")
        csp = response.headers["Content-Security-Policy"]
        self.assertIn("script-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")

    def test_dashboard_requires_login(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            response = client.get("/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_wrong_password_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            login = sign_in(client, password="wrong")
            after = client.get("/")
        self.assertEqual(login.status_code, 401)
        self.assertEqual(after.status_code, 302)

    def test_correct_password_logs_in(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            login = sign_in(client)
            after = client.get("/")
        self.assertEqual(login.status_code, 302)
        self.assertEqual(after.status_code, 200)

    def test_login_is_blocked_after_too_many_failures(self) -> None:
        limiter = LoginLimiter(max_failures=3, window_seconds=60)
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder), limiter).test_client()
            for _ in range(3):
                sign_in(client, password="wrong")
            blocked = sign_in(client)
            print(blocked.get_data(as_text=True))
            after = client.get("/")
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(after.status_code, 302)

    def test_successful_login_clears_the_count(self) -> None:
        limiter = LoginLimiter(max_failures=3, window_seconds=60)
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder), limiter).test_client()
            for _ in range(2):
                sign_in(client, password="wrong")
            sign_in(client)
            for _ in range(2):
                response = sign_in(client, password="wrong")
        self.assertEqual(response.status_code, 401)

    def test_missing_credentials_are_refused(self) -> None:
        with self.assertRaises(ValueError):
            load_credentials({"SIEM_USER": "analyst"})

    def test_credentials_are_read_from_environment(self) -> None:
        env = {
            "SIEM_USER": "analyst",
            "SIEM_PASSWORD_HASH": "some-hash",
            "SIEM_SECRET_KEY": "some-key",
        }
        self.assertEqual(
            load_credentials(env), ("analyst", "some-hash", "some-key")
        )

    def test_login_is_blocked_after_too_many_failures(self) -> None:
        limiter = LoginLimiter(max_failures=3, window_seconds=60)
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder), limiter).test_client()
            for _ in range(3):
                sign_in(client, password="wrong")
            blocked = sign_in(client)
            after = client.get("/")
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(after.status_code, 302)

    def test_successful_login_clears_the_count(self) -> None:
        limiter = LoginLimiter(max_failures=3, window_seconds=60)
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder), limiter).test_client()
            for _ in range(2):
                sign_in(client, password="wrong")
            sign_in(client)
            for _ in range(2):
                response = sign_in(client, password="wrong")
        self.assertEqual(response.status_code, 401)


    def test_login_without_csrf_token_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            response = client.post(
                "/login", data={"username": "analyst", "password": "correct horse"}
            )
            after = client.get("/")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(after.status_code, 302)

    def test_logout_needs_token_and_ends_session(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = logged_in_client(Path(folder))
            refused = client.post("/logout")
            still_in = client.get("/")
            done = client.post("/logout", data={"csrf_token": get_token(client)})
            after = client.get("/")
        self.assertEqual(refused.status_code, 400)
        self.assertEqual(still_in.status_code, 200)
        self.assertEqual(done.status_code, 302)
        self.assertEqual(after.status_code, 302)

    def test_login_page_shows_the_app_name(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            page = client.get("/login").get_data(as_text=True)
        self.assertIn(APP_NAME, page)


    def test_login_page_has_a_logo(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = make_app(Path(folder)).test_client()
            page = client.get("/login").get_data(as_text=True)
        self.assertIn('class="logo"', page)

    def test_dashboard_header_has_logo(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            client = logged_in_client(Path(folder))
            page = client.get("/").get_data(as_text=True)
        self.assertIn('class="logo"', page)


