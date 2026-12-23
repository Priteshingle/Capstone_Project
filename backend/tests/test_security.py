
from app.main import app
from app.security.dependencies import get_current_user, get_current_admin


def test_invalid_token_cannot_query_rag(test_environment):

    client = test_environment["client"]

    # Remove authentication override
    app.dependency_overrides.pop(get_current_user, None)

    response = client.post(
        "/api/v1/ask",
        headers={
            "Authorization": "Bearer invalid.fake.token"
        },
        json={
            "question": "What is the company leave policy?"
        }
    )

    assert response.status_code == 401


def test_missing_token_cannot_query_rag(test_environment):

    client = test_environment["client"]

    app.dependency_overrides.pop(get_current_user, None)

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is the company leave policy?"
        }
    )

    assert response.status_code == 401


def test_invalid_token_cannot_access_documents(test_environment):

    client = test_environment["client"]

    app.dependency_overrides.pop(get_current_admin, None)
    app.dependency_overrides.pop(get_current_user, None)

    response = client.get(
        "/api/v1/documents/",
        headers={
            "Authorization": "Bearer invalid.fake.token"
        }
    )

    assert response.status_code == 401


def test_employee_cannot_delete_document(test_environment):

    client = test_environment["client"]

    # Use actual admin dependency and employee identity
    app.dependency_overrides.pop(get_current_admin, None)

    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": str(test_environment["user_id"]),
        "email": "employee@test.com",
        "role": "user"
    }

    response = client.delete(
        "/api/v1/documents/nonexistent-document"
    )

    assert response.status_code == 403


def test_employee_cannot_list_admin_documents(test_environment):

    client = test_environment["client"]

    # Use actual admin dependency and employee identity
    app.dependency_overrides.pop(get_current_admin, None)

    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": str(test_environment["user_id"]),
        "email": "employee@test.com",
        "role": "user"
    }

    response = client.get(
        "/api/v1/documents/"
    )

    assert response.status_code == 403


def test_invalid_question_payload(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/ask",
        json={}
    )

    assert response.status_code == 422


def test_empty_question(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/ask",
        json={
            "question": ""
        }
    )

    assert response.status_code in [200, 400, 422]
