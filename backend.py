"""
TEAM_M.1 starter backend (Flask).
This is a secure starting point, not a completed likes/payment integration.
Set FIREBASE_SERVICE_ACCOUNT_JSON and ADMIN_UIDS as environment variables.
Never commit service-account JSON, bot tokens, or provider API keys to GitHub.
"""
import os, json
from functools import wraps
from flask import Flask, request, jsonify
import firebase_admin
from firebase_admin import credentials, auth, db

app = Flask(__name__)

service_json = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON")
database_url = os.environ.get("FIREBASE_DATABASE_URL")
if not service_json or not database_url:
    raise RuntimeError("Set FIREBASE_SERVICE_ACCOUNT_JSON and FIREBASE_DATABASE_URL environment variables.")

cred = credentials.Certificate(json.loads(service_json))
firebase_admin.initialize_app(cred, {"databaseURL": database_url})

ADMIN_UIDS = {x.strip() for x in os.environ.get("ADMIN_UIDS", "").split(",") if x.strip()}

def verified_user(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(error="Missing Firebase ID token"), 401
        try:
            request.user = auth.verify_id_token(header.split(" ", 1)[1])
        except Exception:
            return jsonify(error="Invalid Firebase ID token"), 401
        return fn(*args, **kwargs)
    return wrapper

def admin_only(fn):
    @wraps(fn)
    @verified_user
    def wrapper(*args, **kwargs):
        if request.user.get("uid") not in ADMIN_UIDS:
            return jsonify(error="Admin access required"), 403
        return fn(*args, **kwargs)
    return wrapper

@app.get("/health")
def health():
    return jsonify(status="ok", service="TEAM_M1_API")

@app.get("/me")
@verified_user
def me():
    uid = request.user["uid"]
    profile = db.reference(f"users/{uid}").get() or {}
    return jsonify(uid=uid, email=request.user.get("email"), profile=profile)

@app.get("/admin/check")
@admin_only
def admin_check():
    return jsonify(admin=True, uid=request.user["uid"])

# Order creation, balance changes, payment verification and provider calls
# are intentionally not enabled until the provider API contract and pricing
# rules are confirmed. Never trust price/balance values sent by the browser.

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
