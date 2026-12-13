
import os

from flask import Flask, jsonify, request, session

from credentials import (
    create_system,
    get_system,
    public_state,
    revoke_account,
    advance_time,
)
from auditor import (
    audit_revocation,
    send_revocation_notifications,
    contain_residual_access,
)
from resource_service import resource


app = Flask(__name__, static_folder="frontend", static_url_path="")
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment",
)

app.register_blueprint(resource)


def current_system():
    experiment_id = session.get("experiment_id")
    system = get_system(experiment_id)

    if system is None:
        system = create_system()
        session["experiment_id"] = system["experiment_id"]

    return system


def experiment_base_url():
    return os.environ.get(
        "TEST_SERVICE_URL",
        request.host_url.rstrip("/"),
    )


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/state")
def api_state():
    system = current_system()
    return jsonify({"state": public_state(system)})


@app.post("/api/reset")
def api_reset():
    data = request.get_json(silent=True) or {}
    scenario = data.get("scenario", "normal")

    if scenario not in ("normal", "delayed", "lost"):
        return jsonify({"error": "Invalid scenario"}), 400

    system = create_system(scenario)
    session["experiment_id"] = system["experiment_id"]

    return jsonify({
        "state": public_state(system),
        "message": "New experiment created. Original credential issued.",
    })


@app.post("/api/revoke")
def api_revoke():
    system = current_system()

    if system["revocation_requested_at"] is not None:
        return jsonify({"error": "Account already revoked"}), 400

    revoke_account(system)

    notifications = send_revocation_notifications(
        experiment_base_url(),
        system,
    )

    return jsonify({
        "state": public_state(system),
        "notifications": notifications,
    })


@app.post("/api/advance")
def api_advance():
    system = current_system()
    data = request.get_json(silent=True) or {}

    if system["revocation_requested_at"] is None:
        return jsonify({"error": "Revoke the account first"}), 400

    try:
        steps = int(data.get("steps", 1))
    except (TypeError, ValueError):
        return jsonify({"error": "Steps must be an integer"}), 400

    if not 1 <= steps <= 100:
        return jsonify({"error": "Steps must be between 1 and 100"}), 400

    advance_time(system, steps)

    return jsonify({
        "state": public_state(system),
        "message": "Simulation time advanced.",
    })


@app.post("/api/audit")
def api_audit():
    system = current_system()

    if system["revocation_requested_at"] is None:
        return jsonify({"error": "Revoke the account first"}), 400

    audit = audit_revocation(experiment_base_url(), system)

    return jsonify({
        "audit": audit,
        "state": public_state(system),
    })


@app.post("/api/contain")
def api_contain():
    system = current_system()

    if system["revocation_requested_at"] is None:
        return jsonify({"error": "Revoke the account first"}), 400

    if system["containment_performed"]:
        return jsonify({"error": "Containment already performed"}), 400

    results = contain_residual_access(
        experiment_base_url(),
        system,
    )

    audit = audit_revocation(experiment_base_url(), system)

    return jsonify({
        "containment_results": results,
        "audit": audit,
        "state": public_state(system),
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
        threaded=True,
    )


