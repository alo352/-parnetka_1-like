import os
from http.server import BaseHTTPRequestHandler
from firebase_admin import db
from firebase_utils import verify_request, send_json, _firebase_app


def is_admin(user):
    admins = {
        value.strip()
        for value in os.environ.get("ADMIN_UIDS", "").split(",")
        if value.strip()
    }
    return user.get("uid") in admins


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        user = verify_request(self)

        if not user:
            send_json(self, 401, {
                "success": False,
                "error": "Firebase login required"
            })
            return

        if not is_admin(user):
            send_json(self, 403, {
                "success": False,
                "error": "Admin access required"
            })
            return

        try:
            _firebase_app()
            orders = db.reference("orders").get() or {}

            send_json(self, 200, {
                "success": True,
                "orders": orders
            })

        except Exception as e:
            print("ADMIN ORDERS ERROR:", str(e))
            send_json(self, 500, {
                "success": False,
                "error": "Internal server error"
            })
