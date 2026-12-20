import json
import os
from http.server import BaseHTTPRequestHandler
from firebase_admin import db
from firebase_utils import _firebase_app, verify_request, send_json


def calculate_price(likes):
    return 2 + ((likes - 200) // 200) * 1.60


class handler(BaseHTTPRequestHandler):

    def check_admin(self):
        user = verify_request(self)

        if not user:
            return None

        admins = {
            value.strip()
            for value in os.environ.get("ADMIN_UIDS", "").split(",")
            if value.strip()
        }

        if user.get("uid") not in admins:
            return None

        return user

    # Нархҳоро ҳама дида метавонанд
    def do_GET(self):
        try:
            _firebase_app()
            saved = db.reference("settings/prices").get() or {}

            prices = {}

            for likes in range(200, 40001, 200):
                prices[str(likes)] = saved.get(
                    str(likes),
                    round(calculate_price(likes), 2)
                )

            send_json(self, 200, {
                "success": True,
                "prices": prices
            })

        except Exception:
            send_json(self, 500, {"error": "Server error"})

    # Тағйир додани нарх танҳо барои Admin
    def do_POST(self):
        user = self.check_admin()

        if not user:
            send_json(self, 403, {
                "error": "Admin access required"
            })
            return

        try:
            length = int(self.headers.get("Content-Length", 0))

            if length > 10000:
                send_json(self, 413, {
                    "error": "Request too large"
                })
                return

            data = json.loads(self.rfile.read(length))

            likes = int(data.get("likes", 0))
            price = float(data.get("price", 0))

            if likes < 200 or likes > 40000 or likes % 200 != 0:
                send_json(self, 400, {
                    "error": "Invalid likes amount"
                })
                return

            if price < 0.01 or price > 1000000:
                send_json(self, 400, {
                    "error": "Invalid price"
                })
                return

            _firebase_app()

            db.reference(f"settings/prices/{likes}").set(
                round(price, 2)
            )

            send_json(self, 200, {
                "success": True,
                "likes": likes,
                "price": round(price, 2)
            })

        except Exception:
            send_json(self, 400, {
                "error": "Invalid request"
            })
