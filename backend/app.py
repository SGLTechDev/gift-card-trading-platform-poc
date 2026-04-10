import os
import logging
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

load_dotenv()


def create_app(testing=False):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["TESTING"] = testing

    # CORS
    allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    CORS(app, origins=allowed_origins)

    # Rate limiting
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["100 per hour"],
        storage_uri="memory://",
    )

    if testing:
        limiter.enabled = False

    # Request logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    @app.before_request
    def log_request():
        logger.info(
            "%s %s %s",
            request.method,
            request.path,
            datetime.utcnow().isoformat(),
        )

    # Health endpoint
    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({"status": "healthy", "timestamp": datetime.utcnow().isoformat()})

    # Register blueprints
    from api.validation import validation_bp
    from api.pricing import pricing_bp
    from api.payments import payments_bp

    app.register_blueprint(validation_bp)
    app.register_blueprint(pricing_bp)
    app.register_blueprint(payments_bp)

    # Error handlers
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": "Bad request", "message": str(e.description)}), 400

    @app.errorhandler(422)
    def unprocessable(e):
        return jsonify({"error": "Unprocessable entity", "message": str(e.description)}), 422

    @app.errorhandler(500)
    def internal_error(e):
        logger.error("Internal error: %s", str(e))
        return jsonify({"error": "Internal server error", "message": "An unexpected error occurred"}), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_ENV") == "development", port=5000)
