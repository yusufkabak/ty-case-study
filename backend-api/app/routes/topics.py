from flask import Blueprint, jsonify, request, current_app
from pydantic import ValidationError
from app.schemas import CreateTopicsRequest, AlterTopicConfigRequest
from app.errors import ApiError

bp = Blueprint("topics", __name__)

@bp.get("/topics")
def topics_list():
    kafka = current_app.config["KAFKA_FACADE"]
    return jsonify({"topics": kafka.list_topics()})

@bp.post("/topics")
def topics_create():
    kafka = current_app.config["KAFKA_FACADE"]
    payload = request.get_json(silent=True) or {}
    req = CreateTopicsRequest.model_validate(payload)

    # Case “topic-1, topic-2 oluştur” diyor; kullanıcı bu endpoint ile onları yaratabilir.
    results = kafka.create_topics([t.model_dump() for t in req.topics])
    return jsonify({"results": results}), 201

@bp.get("/topics/<topic_name>")
def topic_describe(topic_name: str):
    kafka = current_app.config["KAFKA_FACADE"]
    try:
        data = kafka.describe_topic(topic_name)
        return jsonify(data)
    except KeyError:
        raise ApiError(404, "TOPIC_NOT_FOUND", f"Topic not found: {topic_name}")

@bp.put("/topics/<topic_name>")
def topic_alter(topic_name: str):
    kafka = current_app.config["KAFKA_FACADE"]
    payload = request.get_json(silent=True) or {}
    req = AlterTopicConfigRequest.model_validate(payload)

    result = kafka.alter_topic_configs(topic_name, req.configs)
    status = 200 if result.get("status") == "updated" else 400
    return jsonify(result), status
