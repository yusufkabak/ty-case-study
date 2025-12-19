from flask import Flask, jsonify
from app.config import settings
from app.logging_conf import configure_logging
from app.errors import register_error_handlers
from app.routes import register_routes
from app.kafka_client import KafkaFacade
from app.utils import build_kafka_conf

def create_app() -> Flask:
    configure_logging(settings.log_level)

    app = Flask(__name__)
    app.config["ENV"] = settings.env

    kafka_conf = build_kafka_conf()
    app.config["KAFKA_FACADE"] = KafkaFacade(kafka_conf, admin_timeout_s=settings.kafka_admin_timeout_s)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    register_routes(app)
    register_error_handlers(app)
    return app
