"""User routes — follow this pattern when adding new endpoints."""

from flask import Blueprint, jsonify
from services.users import get_user_by_id, list_users

users_bp = Blueprint("users", __name__)


@users_bp.route("/users", methods=["GET"])
def list_users_route():
    users = list_users()
    return jsonify({"users": users, "total": len(users)})


@users_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user_route(user_id):
    user = get_user_by_id(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)


# TODO: Add GET /users/<int:user_id>/activity route
# Follow the same pattern: call service, return serialized JSON
