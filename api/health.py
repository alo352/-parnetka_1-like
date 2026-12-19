from http.server import BaseHTTPRequestHandler
from firebase_utils import send_json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        send_json(self, 200, {
            "status": "ok",
            "service": "TEAM_M1_API",
            "note": "API is running"
        })
