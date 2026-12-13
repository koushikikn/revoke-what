
def audit_revocation(system, username):
    """Find credentials still accepted after account revocation."""

    if username not in system["users"]:
        raise ValueError("User does not exist")

    if system["users"][username]["active"]:
        raise ValueError("Account has not been revoked")

    still_accepted = []

    for token in system["tokens"]:
        if token["owner"] != username:
            continue

        service = system["services"][token["service"]]

        if service["accepts_tokens"]:
            still_accepted.append({
                "token": token["id"],
                "service": token["service"],
                "elapsed_steps": service["elapsed_steps"]
            })

    return {
        "complete": len(still_accepted) == 0,
        "still_accepted": still_accepted,
        "services_checked": len(system["services"])
    }

