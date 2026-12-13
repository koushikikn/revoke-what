def audit_revocation(system, username):
    """
    Find credentials owned by a user whose account is disabled
    but which a service still accepts.
    """
    user = system["users"].get(username)
    if user is None:
        raise KeyError(f"Unknown user: {username}")

    if user["active"]:
        raise ValueError("Revoke the account before auditing it.")

    issued_tokens = [
        token for token in system["tokens"]
        if token["owner"] == username
    ]

    still_accepted = [
        {
            "token": token["id"],
            "service": token["service"],
        }
        for token in issued_tokens
        if token["active"] and token["service_accepts"]
    ]

    return {
        "user": username,
        "total_credentials": len(issued_tokens),
        "still_accepted": still_accepted,
        "complete": len(still_accepted) == 0,
    }
