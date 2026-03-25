"""Simple Flask API with users endpoint. CSV export needs to be added."""

from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory data store
USERS = [
    {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "role": "admin", "active": True, "joined": "2024-01-15"},
    {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "role": "user", "active": True, "joined": "2024-02-20"},
    {"id": 3, "name": "Charlie, Brown", "email": "charlie@example.com", "role": "user", "active": False, "joined": "2024-03-10"},
    {"id": 4, "name": 'Dana "Dev" Lee', "email": "dana@example.com", "role": "admin", "active": True, "joined": "2024-04-05"},
    {"id": 5, "name": "Eve O'Connor", "email": "eve@example.com", "role": "moderator", "active": True, "joined": "2024-05-12"},
    {"id": 6, "name": "Frank Müller", "email": "frank@example.com", "role": "user", "active": True, "joined": "2024-06-01"},
    {"id": 7, "name": "Grace Park", "email": "grace@example.com", "role": "user", "active": False, "joined": "2024-07-18"},
    {"id": 8, "name": "Hank Williams", "email": "hank@example.com", "role": "moderator", "active": True, "joined": "2024-08-22"},
    {"id": 9, "name": "Ivy Chen", "email": "ivy@example.com", "role": "admin", "active": True, "joined": "2024-09-30"},
    {"id": 10, "name": "Jack Wilson", "email": "jack@example.com", "role": "user", "active": False, "joined": "2024-10-14"},
]


@app.route("/api/users", methods=["GET"])
def list_users():
    """List users with optional filtering."""
    role = request.args.get("role")
    active = request.args.get("active")

    filtered = USERS
    if role:
        filtered = [u for u in filtered if u["role"] == role]
    if active is not None:
        active_bool = active.lower() in ("true", "1", "yes")
        filtered = [u for u in filtered if u["active"] == active_bool]

    page = int(request.args.get("page", 1))
    per_page = int(request.args.get("per_page", 5))
    start = (page - 1) * per_page
    end = start + per_page

    return jsonify({
        "users": filtered[start:end],
        "total": len(filtered),
        "page": page,
        "per_page": per_page,
    })


@app.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Get a single user by ID."""
    user = next((u for u in USERS if u["id"] == user_id), None)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)


# TODO: Add GET /api/users/export/csv endpoint
# Requirements:
# - Return CSV with Content-Type text/csv
# - Support ?columns=name,email,role to select columns (default: all)
# - Support same filtering as /api/users (role, active)
# - Support pagination (page, per_page) — default: all records
# - Properly escape values containing commas, quotes, and special chars
# - Include header row
# - Set Content-Disposition header for file download


if __name__ == "__main__":
    app.run(debug=True, port=5000)
