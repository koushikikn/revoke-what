
from credentials import (
    demo_system,
    revoke_user,
    advance_propagation
)

from auditor import audit_revocation


def show_report(system, title):
    print("\n" + "=" * 48)
    print(title)
    print("=" * 48)

    report = audit_revocation(system, "alice")

    print(f"Services checked: {report['services_checked']}")

    if report["complete"]:
        print("RESULT: All services have stopped accepting credentials.")
    else:
        print("RESULT: REVOCATION INCOMPLETE")

        for item in report["still_accepted"]:
            print(
                f"  WARNING: {item['service']} still accepts "
                f"{item['token']}"
            )

    return report


def main():
    system = demo_system()

    print("REVOKE WHAT?")
    print("Multi-service credential revocation audit")

    print("\nUser: Alice")
    print("Services: Email, Calendar, Files")

    print("\nRevoking Alice's account...")
    revoke_user(system, "alice")

    show_report(system, "AUDIT 1: Immediately after revocation")

    print("\nAdvancing simulated time by one step...")
    advance_propagation(system, 1)

    show_report(system, "AUDIT 2: After one propagation step")

    print("\nAdvancing simulated time by two more steps...")
    advance_propagation(system, 2)

    show_report(system, "AUDIT 3: After three propagation steps")


if __name__ == "__main__":
    main()

