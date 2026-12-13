def demo_system():
    """Return a tiny simulated organisation with two services."""
    return {
        "users": {
            "alice": {"active": True},
        },
        "tokens": [
            {
                "id": "token-1",
                "owner": "alice",
                "service": "email",
                "active": True,
                "service_accepts": True,
            },
            {
                "id": "token-2",
                "owner": "alice",
                "service": "files",
                "active": True,
                "service_accepts": True,
            },
        ],
    }


def revoke_user(system, username):
    """Disable the account. Deliberately does not update service-side tokens."""
    if username not in system["users"]:
        raise KeyError(f"Unknown user: {username}")

    system["users"][username]["active"] = False
