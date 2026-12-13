from credentials import demo_system
from auditor import audit_revocation


def print_audit(report, stage):
    print(f"\n{'=' * 58}\nREVOCATION AUDIT — {stage}\n{'=' * 58}")
    print(f"User: {report['user']} | Account disabled: {report['account_disabled']}")
    print(f"Simulation step: {report['step']}\n")
    for item in report["results"]:
        print(f"{item['service']:<15} {item['status']}")
    print("-" * 58)
    if report["complete"]:
        print("VERDICT: REVOCATION COMPLETE")
    else:
        print("VERDICT: REVOCATION INCOMPLETE")
        for item in report["still_accepted"]:
            print(f"  STILL ACCEPTED: {item['service']}")
    print("=" * 58)


def main():
    system = demo_system()
    system.revoke_user("Alice")
    print_audit(audit_revocation(system), "IMMEDIATELY AFTER REVOCATION")
    system.advance_time(1)
    print_audit(audit_revocation(system), "AFTER ONE PROPAGATION STEP")
    system.advance_time(2)
    print_audit(audit_revocation(system), "AFTER THREE PROPAGATION STEPS")


if __name__ == "__main__":
    main()
