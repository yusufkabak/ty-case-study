from flask import Blueprint, jsonify, current_app
from app.errors import ApiError

bp = Blueprint("consumer_groups", __name__)

@bp.get("/consumer-groups")
def groups_list():
    kafka = current_app.config["KAFKA_FACADE"]
    return jsonify({"consumer_groups": kafka.list_consumer_groups()})

@bp.get("/consumer-groups/<group_id>")
def group_detail(group_id: str):
    kafka = current_app.config["KAFKA_FACADE"]
    try:
        data = kafka.consumer_group_details(group_id)
        return jsonify(data)
    except Exception as e:
        raise ApiError(404, "CONSUMER_GROUP_NOT_FOUND", f"Group not found or not describable: {group_id}")
