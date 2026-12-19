import os
from http.server import BaseHTTPRequestHandler
from firebase_utils import verify_request, send_json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        user = verify_request(self)
        if not user:
            send_json(self, 401, {"error": "Firebase login required"})
            return
        admins = {
            value.strip()
            for value in os.environ.get("ADMIN_UIDS", "").split(",")
            if value.strip()
        }
        if user.get("uid") not in admins:
            send_json(self, 403, {"error": "Admin access required"})
            return
        send_json(self, 200, {"admin": True, "uid": user["uid"]})
