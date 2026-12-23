def test_employee_can_query_rag(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is the company leave policy?"
        }
    )

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

    assert response.status_code == 200






def test_admin_can_query_rag(test_environment):

    from app.main import app
    from app.security.dependencies import get_current_user

    client = test_environment["client"]

    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": str(test_environment["admin_id"]),
        "email": "admin@test.com",
        "role": "admin"
    }

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is the company leave policy?"
        }
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Test company answer."





def test_unauthenticated_user_cannot_query_rag(test_environment):

    from app.main import app
    from app.security.dependencies import get_current_user

    client = test_environment["client"]

    
    app.dependency_overrides.pop(
        get_current_user,
        None
    )

    response = client.post(
        "/api/v1/ask",
        json={
            "question": "What is the company leave policy?"
        }
    )

    print("STATUS:", response.status_code)
    print("RESPONSE:", response.json())

    assert response.status_code == 401