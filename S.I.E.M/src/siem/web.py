import argparse
import hmac
import json
import os
import sys
import secrets
from pathlib import Path
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from siem.limiter import LoginLimiter
from siem.store import EventStore

CSP = (
    "default-src 'none'; "
    "style-src 'self'; "
    "script-src 'none'; "
    "frame-ancestors 'none'; "
    "base-uri 'none'; "
    "form-action 'self'"
)

APP_NAME = "EnSec"
APP_TAGLINE = "Security event monitor"


def read_alerts(path: Path) -> list[dict]:
    alerts = []

    if not path.exists():
        return alerts
    with open(path, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            try:
                alerts.append(json.loads(line))
            except ValueError:
                continue
    return alerts

def load_credentials(env=None) -> tuple[str, str, str]:
    env = os.environ if env is None else env
    names = ("SIEM_USER", "SIEM_PASSWORD_HASH", "SIEM_SECRET_KEY")
    missing = [name for name in names if not env.get(name)]
    if missing:
        raise ValueError("missing environment variables: " + ", ".join(missing))
    return env["SIEM_USER"], env["SIEM_PASSWORD_HASH"], env["SIEM_SECRET_KEY"]

def _csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_hex(32)
        session["csrf_token"] = token
    return token


def _csrf_ok() -> bool:
    sent = request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    return bool(expected) and hmac.compare_digest(sent.encode(), expected.encode())


def create_app(db_path: Path, alerts_path: Path, admin_user: str, admin_hash: str, secret_key: str, limiter: LoginLimiter | None = None) -> Flask:

    app = Flask(__name__)
    app.jinja_env.globals["app_name"] = APP_NAME
    app.jinja_env.globals["app_tagline"] = APP_TAGLINE
    app.jinja_env.globals["csrf_token"] = _csrf_token

    if limiter is None:
        limiter = LoginLimiter(max_failures=5, window_seconds=300)
    app.config.update(
        SECRET_KEY = secret_key,
        SESSION_COOKIE_HTTPONLY = True,
        SESSION_COOKIE_SAMESITE = "Lax"
    )
    @app.after_request
    def add_security_headers(response):
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.before_request
    def require_login():
        if request.endpoint in ("login", "static"):
            return None
        if not session.get("user"):
            return redirect(url_for("login"))
        return  None

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html", error=None)
        address = request.remote_addr or "unknown"

        if not _csrf_ok():
            return render_template(
                "login.html", error="Session expired. Reload the page and try again."
            ), 400

        if limiter.is_blocked(address):
            return render_template(
                "login.html", error="Too many attempts. Try again later."
            ), 429

        username = request.form.get("username", "")
        password = request.form.get("password", "")
        user_ok = hmac.compare_digest(username.encode(), admin_user.encode())
        pass_ok = check_password_hash(admin_hash, password)

        if user_ok and pass_ok:
            limiter.reset(address)
            session.clear()
            session["user"] = username
            return redirect(url_for("index"))

        limiter.record_failure(address)
        return render_template("login.html", error="Invalid username or password"), 401

    @app.post("/logout")
    def logout():
        if not _csrf_ok():
            return "Bad request", 400
        session.clear()
        return redirect(url_for("login"))

    @app.get('/')
    def index():
        events = EventStore(db_path).load()
        alerts = read_alerts(alerts_path)
        return render_template("index.html", events = events, alerts = alerts)

    return app

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Serve the SIEM dashboard.")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--alerts", required=True, type=Path)
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args(argv)
    try:
        user, password_hash, secret_key = load_credentials()
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    app = create_app(args.db, args.alerts, user, password_hash, secret_key)
    app.run(host="127.0.0.1", port=args.port, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())