
from flask import Blueprint, jsonify, request

from credentials import (
    get_system,
    find_service,
    credential_is_accepted,
)

resource = Blueprint("resource", __name__)


def get_authorized_system():
    experiment_id = request.headers.get("X-Experiment-ID")
    system = get_system(experiment_id)

    if system is None:
        return None, (jsonify({"error": "Unknown experiment"}), 404)

    expected = "Bearer " + system["original_credential"]

    if request.headers.get("Authorization") != expected:
        return None, (jsonify({"error": "Invalid credential"}), 401)

    return system, None


@resource.get("/test-service/<path:service_name>/protected")
def protected_resource(service_name):
    system, error = get_authorized_system()
    if error:
        return error

    service = find_service(system, service_name)
    if service is None:
        return jsonify({"error": "Unknown service"}), 404

    if credential_is_accepted(service, system):
        if system["revocation_requested_at"] is not None:
            service["successful_attempts"] += 1

        return jsonify({
            "access": "granted",
            "service": service_name,
            "resource": service["resource"],
        }), 200

    return jsonify({
        "access": "denied",
        "service": service_name,
        "reason": "Credential revoked or invalidated",
    }), 401


@resource.post("/test-service/<path:service_name>/revoke")
def receive_revocation(service_name):
    system, error = get_authorized_system()
    if error:
        return error

    service = find_service(system, service_name)
    if service is None:
        return jsonify({"error": "Unknown service"}), 404

    if not service["notification_expected"]:
        return jsonify({
            "received": False,
            "reason": "Notification dropped in this test scenario",
        }), 202

    service["notification_received"] = True
    service["revocation_effective_at"] = (
        system["step"] + service["revocation_delay"]
    )

    return jsonify({
        "received": True,
        "effective_at": service["revocation_effective_at"],
    }), 200


@resource.post("/test-service/<path:service_name>/invalidate")
def emergency_invalidate(service_name):
    system, error = get_authorized_system()
    if error:
        return error

    service = find_service(system, service_name)
    if service is None:
        return jsonify({"error": "Unknown service"}), 404

    service["emergency_invalidated"] = True

    return jsonify({
        "invalidated": True,
        "service": service_name,
    }), 200
