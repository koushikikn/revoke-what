import pytest

from credentials import demo_system, revoke_user
from auditor import audit_revocation


def test_finds_tokens_still_accepted_after_account_revocation():
    system = demo_system()
    revoke_user(system, "alice")

    report = audit_revocation(system, "alice")

    assert report["complete"] is False
    assert len(report["still_accepted"]) == 2


def test_reports_complete_when_services_stop_accepting_tokens():
    system = demo_system()
    revoke_user(system, "alice")

    for token in system["tokens"]:
        token["service_accepts"] = False

    report = audit_revocation(system, "alice")

    assert report["complete"] is True
    assert report["still_accepted"] == []


def test_requires_account_to_be_revoked_before_audit():
    system = demo_system()

    with pytest.raises(ValueError):
        audit_revocation(system, "alice")
