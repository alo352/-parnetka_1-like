import json
import os
from http.server import BaseHTTPRequestHandler
from firebase_admin import db
from firebase_utils import verify_request, send_json, _firebase_app


ALLOWED_STATUSES = {
    "pending",
    "completed",
    "cancelled"
}


def is_admin(user):
    admins = {
        value.strip()
        for value in os.environ.get("ADMIN_UIDS", "").split(",")
        if value.strip()
    }
    return user.get("uid") in admins


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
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
            length = int(self.headers.get("Content-Length", 0))

            if length <= 0 or length > 10000:
                send_json(self, 400, {
                    "success": False,
                    "error": "Invalid request body"
                })
                return

            body = self.rfile.read(length)
            data = json.loads(body.decode("utf-8"))

            order_id = str(data.get("orderId", "")).strip()
            status = str(data.get("status", "")).strip()

            if not order_id:
                send_json(self, 400, {
                    "success": False,
                    "error": "Order ID required"
                })
                return

            if status not in ALLOWED_STATUSES:
                send_json(self, 400, {
                    "success": False,
                    "error": "Invalid status"
                })
                return

            _firebase_app()

            order_ref = db.reference("orders").child(order_id)
            order = order_ref.get()

            if not order:
                send_json(self, 404, {
                    "success": False,
                    "error": "Order not found"
                })
                return

            order_ref.update({
                "status": status
            })

            send_json(self, 200, {
                "success": True,
                "message": "Order status updated",
                "orderId": order_id,
                "status": status
            })

        except Exception as e:
            print("ORDER STATUS ERROR:", str(e))
            send_json(self, 500, {
                "success": False,
                "error": "Internal server error"
            })
