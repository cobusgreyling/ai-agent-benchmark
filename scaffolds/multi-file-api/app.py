"""Flask app with layered architecture."""

from flask import Flask
from routes.users import users_bp

app = Flask(__name__)
app.register_blueprint(users_bp, url_prefix="/api")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
