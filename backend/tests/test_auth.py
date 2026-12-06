def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["app"] == "SmartStudy AI"


def test_register_student_success(client):
    payload = {
        "email": "brandnew_student@duytan.edu.vn",
        "full_name": "Nguyen Van A",
        "password": "Password@123",
        "role_name": "STUDENT"
    }
    response = client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == payload["email"]
    assert data["full_name"] == payload["full_name"]
    assert data["is_active"] is True
    assert data["role"]["name"] == "STUDENT"
    assert "id" in data


def test_register_duplicate_email(client):
    payload = {
        "email": "duplicate@duytan.edu.vn",
        "full_name": "Duplicate User",
        "password": "Password@123",
        "role_name": "STUDENT"
    }
    res1 = client.post("/api/v1/auth/register", json=payload)
    assert res1.status_code == 201
    
    res2 = client.post("/api/v1/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already registered" in res2.json()["detail"]


def test_login_success(client):
    # Register student and login
    user_payload = {
        "email": "logintest@duytan.edu.vn",
        "full_name": "Login Tester",
        "password": "CorrectPassword123!",
        "role_name": "STUDENT"
    }
    reg_res = client.post("/api/v1/auth/register", json=user_payload)
    assert reg_res.status_code == 201

    # Login
    login_payload = {
        "email": "logintest@duytan.edu.vn",
        "password": "CorrectPassword123!"
    }
    response = client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == user_payload["email"]
    assert data["user"]["role"]["name"] == "STUDENT"


def test_register_blocks_lecturer_self_registration_and_normalizes_email(client):
    # Public registration cannot create LECTURER accounts
    lec_reg = client.post("/api/v1/auth/register", json={
        "email": "self_lecturer@duytan.edu.vn",
        "full_name": "Self Lecturer",
        "password": "Password123!",
        "role_name": "LECTURER",
    })
    assert lec_reg.status_code == 403

    # Register with mixed-case email -> stored lowercase, duplicate blocked, login works case-insensitively
    ok_reg = client.post("/api/v1/auth/register", json={
        "email": "CaseUser@DuyTan.edu.vn",
        "full_name": "Case User",
        "password": "Password123!",
        "role_name": "STUDENT",
    })
    assert ok_reg.status_code == 201
    assert ok_reg.json()["email"] == "caseuser@duytan.edu.vn"

    dup_reg = client.post("/api/v1/auth/register", json={
        "email": "caseuser@duytan.edu.vn",
        "full_name": "Case User Dup",
        "password": "Password123!",
        "role_name": "STUDENT",
    })
    assert dup_reg.status_code == 400

    case_login = client.post("/api/v1/auth/login", json={
        "email": "  CASEUSER@duytan.edu.vn ",
        "password": "Password123!",
    })
    assert case_login.status_code == 200
    assert case_login.json()["user"]["email"] == "caseuser@duytan.edu.vn"


def test_login_wrong_password(client):
    payload = {
        "email": "wrongpwd@duytan.edu.vn",
        "full_name": "Wrong Pwd User",
        "password": "InitialPassword123!",
        "role_name": "STUDENT"
    }
    client.post("/api/v1/auth/register", json=payload)

    login_res = client.post("/api/v1/auth/login", json={
        "email": "wrongpwd@duytan.edu.vn",
        "password": "IncorrectPassword"
    })
    assert login_res.status_code == 401
    assert "Incorrect email or password" in login_res.json()["detail"]


def test_refresh_token_success(client):
    # Register and login
    email = "refreshtest@duytan.edu.vn"
    client.post("/api/v1/auth/register", json={
        "email": email,
        "full_name": "Refresh Tester",
        "password": "Password123!",
        "role_name": "STUDENT"
    })
    login_res = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Password123!"
    })
    refresh_token = login_res.json()["refresh_token"]

    # Refresh
    refresh_res = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh_res.status_code == 200
    data = refresh_res.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_get_current_user_me(client):
    email = "metest@duytan.edu.vn"
    client.post("/api/v1/auth/register", json={
        "email": email,
        "full_name": "Me Tester",
        "password": "Password123!",
        "role_name": "STUDENT"
    })
    login_res = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Password123!"
    })
    token = login_res.json()["access_token"]

    # Get /me with header
    headers = {"Authorization": f"Bearer {token}"}
    me_res = client.get("/api/v1/auth/me", headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["email"] == email


def test_get_me_unauthorized(client):
    res = client.get("/api/v1/auth/me")
    assert res.status_code == 401


def test_production_rejects_default_or_short_secret_key():
    import pytest
    from app.config import Settings, DEFAULT_DEV_SECRET_KEY

    with pytest.raises(RuntimeError):
        Settings(ENVIRONMENT="production", SECRET_KEY=DEFAULT_DEV_SECRET_KEY).validate_runtime_security()

    with pytest.raises(RuntimeError):
        Settings(ENVIRONMENT="production", SECRET_KEY="too-short-key").validate_runtime_security()

    Settings(
        ENVIRONMENT="production",
        SECRET_KEY="a-very-strong-production-secret-key-at-least-32-chars",
    ).validate_runtime_security()
