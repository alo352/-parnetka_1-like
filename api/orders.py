import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from firebase_admin import db
from firebase_utils import verify_request, send_json, _firebase_app
STARS_PRICES = {
    5000: 220,
    10000: 418,
    15000: 627,
    20000: 836,
}
def get_price(amount):
    _firebase_app()
    prices = db.reference("settings/prices").get() or {}
    saved_price = prices.get(str(amount))
    if saved_price is not None:
        return float(saved_price)
    return round(
        2 + ((amount - 200) // 200) * 1.60,
        2
    )
class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        user = verify_request(self)
        if not user:
            send_json(self, 401, {
                "success": False,
                "error": "Firebase login required"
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
            uid = str(data.get("uid", "")).strip()
            amount = int(data.get("amount", 0))
            if not uid.isdigit() or not 6 <= len(uid) <= 15:
                send_json(self, 400, {
                    "success": False,
                    "error": "Invalid Free Fire UID"
                })
                return
            if amount < 200 or amount > 40000 or amount % 200 != 0:
                send_json(self, 400, {
                    "success": False,
                    "error": "Invalid likes package"
                })
                return
            price = get_price(amount)
            stars = STARS_PRICES.get(amount)
            order = {
                "userId": user["uid"],
                "email": user.get("email", ""),
                "freeFireUID": uid,
                "likes": amount,
                "priceTJS": price,
                "stars": stars,
                "status": "pending",
                "createdAt": datetime.now(timezone.utc).isoformat()
            }
            _firebase_app()
            ref = db.reference("orders").push(order)
            send_json(self, 201, {
                "success": True,
                "message": "Order created successfully",
                "orderId": ref.key,
                "order": order
            })
        except Exception as e:
            print("ORDER ERROR:", str(e))
            send_json(self, 500, {
                "success": False,
                "error": "Internal server error"
            })
    def do_GET(self):
        user = verify_request(self)
        if not user:
            send_json(self, 401, {
                "success": False,
                "error": "Firebase login required"
            })
            return
        try:
            _firebase_app()
            orders = db.reference("orders").get() or {}
            my_orders = {}
            for order_id, order in orders.items():
                if order.get("userId") == user["uid"]:
                    my_orders[order_id] = order
            send_json(self, 200, {
                "success": True,
                "orders": my_orders
            })
        except Exception as e:
            print("GET ORDERS ERROR:", str(e))
            send_json(self, 500, {
                "success": False,
                "error": "Internal server error"
            })
    def do_OPTIONS(self):
        send_json(self, 200, {
            "success": True
        })
