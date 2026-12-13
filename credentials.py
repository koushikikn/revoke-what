
import secrets

SYSTEMS = {}

SERVICE_CONFIG = {
    "Email": {"resource": "Email account", "delay": 0},
    "Calendar": {"resource": "Private calendar", "delay": 1},
    "Files": {"resource": "Confidential files", "delay": 2},
    "Legacy API": {"resource": "Internal records API", "delay": 3},
}


def create_system(scenario="normal"):
    if scenario not in ("normal", "delayed", "lost"):
        raise ValueError("Invalid scenario")

    services = []

    for name, config in SERVICE_CONFIG.items():
        delay = config["delay"]
        notification_expected = True

        if scenario == "delayed" and name == "Legacy API":
            delay = 6

        if scenario == "lost" and name == "Legacy API":
            notification_expected = False

        services.append({
            "name": name,
            "resource": config["resource"],
            "revocation_delay": delay,
            "notification_expected": notification_expected,
            "notification_received": False,
            "revocation_effective_at": None,
            "emergency_invalidated": False,
            "successful_attempts": 0,
        })

    system = {
        "experiment_id": secrets.token_urlsafe(16),
        "scenario": scenario,
        "step": 0,
        "username": "Alice",
        "account_disabled": False,
        "revocation_requested_at": None,
        "original_credential": secrets.token_urlsafe(32),
        "services": services,
        "containment_performed": False,
        "containment_results": [],
    }

    SYSTEMS[system["experiment_id"]] = system
    return system


def get_system(experiment_id):
    if not experiment_id:
        return None
    return SYSTEMS.get(experiment_id)


def find_service(system, service_name):
    for service in system["services"]:
        if service["name"] == service_name:
            return service
    return None


def credential_is_accepted(service, system):
    if service["emergency_invalidated"]:
        return False

    if system["revocation_requested_at"] is None:
        return True

    if not service["notification_received"]:
        return True

    effective_at = service["revocation_effective_at"]

    if effective_at is None:
        return True

    return system["step"] < effective_at


def revoke_account(system):
    if system["revocation_requested_at"] is not None:
        return system

    system["account_disabled"] = True
    system["revocation_requested_at"] = system["step"]
    return system


def advance_time(system, steps=1):
    steps = max(1, min(int(steps), 100))
    system["step"] += steps
    return system


def public_state(system):
    return {
        "experiment_id": system["experiment_id"],
        "scenario": system["scenario"],
        "step": system["step"],
        "username": system["username"],
        "account_disabled": system["account_disabled"],
        "revocation_requested_at": system["revocation_requested_at"],
        "services": [
            {
                "name": service["name"],
                "resource": service["resource"],
                "notification_received": service["notification_received"],
                "successful_attempts": service["successful_attempts"],
            }
            for service in system["services"]
        ],
        "containment_performed": system["containment_performed"],
        "containment_results": system["containment_results"],
    }



