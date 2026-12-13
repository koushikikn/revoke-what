
import pytest

from credentials import (
    SYSTEMS,
    create_system,
    revoke_account,
    advance_time,
)
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def prepare_revocation(system):
    revoke_account(system)


def notify_service(client, system, service_name):
    return client.post(
        f"/test-service/{service_name}/revoke",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )


def test_original_credential_accepted_before_revocation(client):
    system = create_system()
    response = client.get(
        "/test-service/Email/protected",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )
    assert response.status_code == 200


def test_wrong_credential_rejected(client):
    system = create_system()
    response = client.get(
        "/test-service/Email/protected",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": "Bearer wrong-credential",
        },
    )
    assert response.status_code == 401


def test_normal_notification_revokes_credential(client):
    system = create_system()
    prepare_revocation(system)

    response = notify_service(client, system, "Email")
    assert response.status_code == 200

    access = client.get(
        "/test-service/Email/protected",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )
    assert access.status_code == 401


def test_lost_notification_leaves_credential_usable(client):
    system = create_system("lost")
    prepare_revocation(system)

    response = notify_service(client, system, "Legacy API")
    assert response.status_code == 202

    advance_time(system, 20)

    access = client.get(
        "/test-service/Legacy API/protected",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )
    assert access.status_code == 200


def test_delayed_notification_eventually_revokes_credential(client):
    system = create_system("delayed")
    prepare_revocation(system)

    response = notify_service(client, system, "Legacy API")
    assert response.status_code == 200

    headers = {
        "X-Experiment-ID": system["experiment_id"],
        "Authorization": f"Bearer {system['original_credential']}",
    }

    before = client.get(
        "/test-service/Legacy API/protected",
        headers=headers,
    )
    assert before.status_code == 200

    advance_time(system, 6)

    after = client.get(
        "/test-service/Legacy API/protected",
        headers=headers,
    )
    assert after.status_code == 401


def test_emergency_invalidation_rejects_credential(client):
    system = create_system()
    prepare_revocation(system)

    response = client.post(
        "/test-service/Email/invalidate",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )
    assert response.status_code == 200

    access = client.get(
        "/test-service/Email/protected",
        headers={
            "X-Experiment-ID": system["experiment_id"],
            "Authorization": f"Bearer {system['original_credential']}",
        },
    )
    assert access.status_code == 401

