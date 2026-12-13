from credentials import demo_system, revoke_user
from auditor import audit_revocation


def main():
    system = demo_system()

    print("\nREVOKE WHAT? — revocation check")
    print("--------------------------------")
    print("Compromised identity: alice")
    print("Action: revoke alice's account\n")

    revoke_user(system, "alice")

    report = audit_revocation(system, "alice")

    print(f"Account active: {system['users']['alice']['active']}")
    print(f"Credentials issued: {report['total_credentials']}")
    print(f"Credentials still accepted: {len(report['still_accepted'])}")

    if report["still_accepted"]:
        print("\nWARNING: access may still exist:")
        for item in report["still_accepted"]:
            print(f"  - {item['token']} is still accepted by {item['service']}")
    else:
        print("\nNo surviving credentials found in this simulation.")

    print("\nImportant: this is a simulation, not a check of real services.")


if __name__ == "__main__":
    main()
