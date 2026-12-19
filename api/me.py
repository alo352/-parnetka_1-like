from http.server import BaseHTTPRequestHandler
from firebase_admin import db
from firebase_utils import _firebase_app, verify_request, send_json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        user = verify_request(self)
        if not user:
            send_json(self, 401, {"error": "Firebase login required"})
            return
        try:
            _firebase_app()
            uid = user["uid"]
            profile = db.reference(f"users/{uid}").get() or {}
            send_json(self, 200, {
                "uid": uid,
                "email": user.get("email"),
                "profile": profile
            })
        except Exception:
            send_json(self, 500, {"error": "Server configuration error"})
