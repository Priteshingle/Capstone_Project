
def test_employee_registration(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newemployee@test.com",
            "password": "Employee123"
        }
    )

    assert response.status_code == 200
    assert response.json()["email"] == "newemployee@test.com"
    assert response.json()["role"] == "user"


def test_duplicate_registration(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "employee@test.com",
            "password": "Employee123"
        }
    )

    assert response.status_code == 409


def test_employee_login(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "employee@test.com",
            "password": "Employee123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_admin_login(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "admin@test.com",
            "password": "Admin12345"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_invalid_login(test_environment):

    client = test_environment["client"]

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "employee@test.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_change_password(test_environment):

    client = test_environment["client"]
    database = test_environment["database"]

    response = client.patch(
        "/api/v1/auth/change-password",
        json={
            "current_password": "Employee123",
            "new_password": "NewEmployee123",
            "confirm_password": "NewEmployee123"
        }
    )

    assert response.status_code == 200

    # Verify new password works
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "employee@test.com",
            "password": "NewEmployee123"
        }
    )

    assert login_response.status_code == 200


def test_change_password_wrong_current_password(test_environment):

    client = test_environment["client"]

    response = client.patch(
        "/api/v1/auth/change-password",
        json={
            "current_password": "WrongPassword123",
            "new_password": "NewEmployee123",
            "confirm_password": "NewEmployee123"
        }
    )

    assert response.status_code == 400
