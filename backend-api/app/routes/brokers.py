from flask import Blueprint, jsonify, current_app

bp = Blueprint("brokers", __name__)

@bp.get("/brokers")
def brokers_list():
    kafka = current_app.config["KAFKA_FACADE"]
    return jsonify({"brokers": kafka.list_brokers()})
