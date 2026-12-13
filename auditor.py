
import requests
from urllib.parse import quote


def request_headers(system):
    return {
        "Authorization": "Bearer " + system["original_credential"],
        "X-Experiment-ID": system["experiment_id"],
    }


def service_url(base_url, service_name, endpoint):
    name = quote(service_name, safe="")
    return (
        base_url.rstrip("/")
        + "/test-service/"
        + name
        + "/"
        + endpoint
    )


def probe_service(base_url, system, service_name):
    try:
        response = requests.get(
            service_url(base_url, service_name, "protected"),
            headers=request_headers(system),
            timeout=5,
        )

        return {
            "service": service_name,
            "resource": next(
                s["resource"] for s in system["services"]
                if s["name"] == service_name
            ),
            "accepted": response.status_code == 200,
            "http_status": response.status_code,
            "error": None,
        }

    except requests.RequestException as exc:
        return {
            "service": service_name,
            "resource": service_name,
            "accepted": None,
            "http_status": None,
            "error": str(exc),
        }


def send_revocation_notifications(base_url, system):
    results = {}

    for service in system["services"]:
        name = service["name"]

        try:
            response = requests.post(
                service_url(base_url, name, "revoke"),
                headers=request_headers(system),
                timeout=5,
            )

            results[name] = {
                "http_status": response.status_code,
                **response.json(),
            }

        except (requests.RequestException, ValueError) as exc:
            results[name] = {
                "received": False,
                "reason": str(exc),
            }

    return results


def audit_revocation(base_url, system):
    results = [
        probe_service(base_url, system, service["name"])
        for service in system["services"]
    ]

    remaining = [
        item["service"]
        for item in results
        if item["accepted"] is True
    ]

    unknown = [
        item["service"]
        for item in results
        if item["accepted"] is None
    ]

    attempts = sum(
        service["successful_attempts"]
        for service in system["services"]
    )

    return {
        "scenario": system["scenario"],
        "step": system["step"],
        "account_disabled": system["account_disabled"],
        "steps_since_revocation": (
            None if system["revocation_requested_at"] is None
            else system["step"] - system["revocation_requested_at"]
        ),
        "complete": not remaining and not unknown,
        "still_accepted": remaining,
        "unknown_services": unknown,
        "successful_unauthorized_attempts": attempts,
        "results": results,
        "containment_performed": system["containment_performed"],
        "containment_results": system["containment_results"],
    }


def contain_residual_access(base_url, system):
    before = audit_revocation(base_url, system)
    results = []

    for item in before["results"]:
        name = item["service"]

        if item["accepted"] is not True:
            results.append({
                "service": name,
                "was_accepted": False,
                "accepted_after": item["accepted"],
                "contained": False,
            })
            continue

        try:
            response = requests.post(
                service_url(base_url, name, "invalidate"),
                headers=request_headers(system),
                timeout=5,
            )

            invalidated = (
                response.ok
                and response.json().get("invalidated") is True
            )

        except (requests.RequestException, ValueError):
            invalidated = False

        replay = probe_service(base_url, system, name)

        results.append({
            "service": name,
            "was_accepted": True,
            "accepted_after": replay["accepted"],
            "contained": (
                invalidated and replay["accepted"] is False
            ),
        })

    system["containment_performed"] = True
    system["containment_results"] = results

    return results

