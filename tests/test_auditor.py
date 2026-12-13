
import pytest

from credentials import (
    demo_system,
    revoke_user,
    advance_propagation
)

from auditor import audit_revocation


def test_finds_credentials_still_accepted():
    system = demo_system()
    revoke_user(system, "alice")

    report = audit_revocation(system, "alice")

    assert report["complete"] is False
    assert len(report["still_accepted"]) == 2


def test_immediate_revocation_stops_email_access():
    system = demo_system()
    revoke_user(system, "alice")

    report = audit_revocation(system, "alice")

    remaining_services = [
        item["service"] for item in report["still_accepted"]
    ]

    assert "Email" not in remaining_services


def test_calendar_revocation_propagates_after_one_step():
    system = demo_system()
    revoke_user(system, "alice")

    advance_propagation(system, 1)

    report = audit_revocation(system, "alice")

    remaining_services = [
        item["service"] for item in report["still_accepted"]
    ]

    assert "Calendar" not in remaining_services
    assert "Files" in remaining_services


def test_all_services_eventually_stop_accepting_credentials():
    system = demo_system()
    revoke_user(system, "alice")

    advance_propagation(system, 3)

    report = audit_revocation(system, "alice")

    assert report["complete"] is True
    assert report["still_accepted"] == []


def test_cannot_audit_active_account():
    system = demo_system()

    with pytest.raises(ValueError):
        audit_revocation(system, "alice")

