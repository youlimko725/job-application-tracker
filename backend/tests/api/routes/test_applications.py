import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.core.config import settings
from tests.utils.application import create_random_application


def test_create_application(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {
        "company": "Acme",
        "role": "Software Engineer",
        "status": "applied",
        "job_url": "https://example.com/jobs/123",
        "notes": "Recruiter reached out on LinkedIn",
    }
    response = client.post(
        f"{settings.API_V1_STR}/applications/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["company"] == data["company"]
    assert content["role"] == data["role"]
    assert content["status"] == data["status"]
    assert content["job_url"] == data["job_url"]
    assert content["notes"] == data["notes"]
    assert "id" in content
    assert "owner_id" in content
    assert "applied_date" in content


def test_create_application_defaults_to_applied(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"company": "Acme", "role": "AI Engineer"}
    response = client.post(
        f"{settings.API_V1_STR}/applications/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["status"] == "applied"
    assert content["job_url"] is None
    assert content["notes"] is None


def test_create_application_invalid_status(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"company": "Acme", "role": "Software Engineer", "status": "ghosted"}
    response = client.post(
        f"{settings.API_V1_STR}/applications/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 422


def test_read_application(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    response = client.get(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["company"] == application.company
    assert content["role"] == application.role
    assert content["status"] == application.status
    assert content["id"] == str(application.id)
    assert content["owner_id"] == str(application.owner_id)


def test_read_application_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/applications/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Application not found"


def test_read_application_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    response = client.get(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_read_applications(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    create_random_application(db)
    create_random_application(db)
    response = client.get(
        f"{settings.API_V1_STR}/applications/",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) >= 2


def test_read_applications_filter_by_status(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    response = client.get(
        f"{settings.API_V1_STR}/applications/?status=interview",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert all(app["status"] == "interview" for app in content["data"])
    assert str(application.id) not in [app["id"] for app in content["data"]]


def test_update_application_status(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    data = {"status": "interview", "notes": "Onsite scheduled for Friday"}
    response = client.put(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["status"] == data["status"]
    assert content["notes"] == data["notes"]
    assert content["company"] == application.company
    assert content["id"] == str(application.id)
    assert content["owner_id"] == str(application.owner_id)


def test_update_application_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"status": "offer"}
    response = client.put(
        f"{settings.API_V1_STR}/applications/{uuid.uuid4()}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Application not found"


def test_update_application_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    data = {"status": "offer"}
    response = client.put(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=normal_user_token_headers,
        json=data,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_delete_application(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    response = client.delete(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["message"] == "Application deleted successfully"


def test_delete_application_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.delete(
        f"{settings.API_V1_STR}/applications/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Application not found"


def test_delete_application_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    application = create_random_application(db)
    response = client.delete(
        f"{settings.API_V1_STR}/applications/{application.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"
