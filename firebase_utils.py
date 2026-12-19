import json
import os
import firebase_admin
from firebase_admin import auth, credentials, db

def _firebase_app():
    try:
        return firebase_admin.get_app()
    except ValueError:
        raw = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON")
        database_url = os.environ.get("FIREBASE_DATABASE_URL")
        if not raw or not database_url:
            raise RuntimeError("Missing Firebase environment variables")
        service_account = json.loads(raw)
        return firebase_admin.initialize_app(
            credentials.Certificate(service_account),
            {"databaseURL": database_url},
        )

def verify_request(handler):
    header = handler.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        _firebase_app()
        return auth.verify_id_token(header.split(" ", 1)[1])
    except Exception:
        return None

def send_json(handler, status, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Cache-Control", "no-store")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)
