
def demo_system():
    """Create a simulated user and three independent services."""

    return {
        "users": {
            "alice": {
                "active": True
            }
        },

        "services": {
            "Email": {
                "accepts_tokens": True,
                "revocation_delay": 0,
                "elapsed_steps": 0
            },
            "Calendar": {
                "accepts_tokens": True,
                "revocation_delay": 1,
                "elapsed_steps": 0
            },
            "Files": {
                "accepts_tokens": True,
                "revocation_delay": 3,
                "elapsed_steps": 0
            }
        },

        "tokens": [
            {"id": "email-token", "owner": "alice", "service": "Email"},
            {"id": "calendar-token", "owner": "alice", "service": "Calendar"},
            {"id": "files-token", "owner": "alice", "service": "Files"}
        ]
    }


def revoke_user(system, username):
    """Disable an account and begin revocation across services."""

    if username not in system["users"]:
        raise ValueError("User does not exist")

    system["users"][username]["active"] = False

    for service in system["services"].values():
        service["elapsed_steps"] = 0

        # Services with zero delay revoke immediately.
        if service["revocation_delay"] == 0:
            service["accepts_tokens"] = False


def advance_propagation(system, steps=1):
    """Simulate time passing while revocation propagates."""

    for service in system["services"].values():
        if service["accepts_tokens"]:
            service["elapsed_steps"] += steps

            if service["elapsed_steps"] >= service["revocation_delay"]:
                service["accepts_tokens"] = False

