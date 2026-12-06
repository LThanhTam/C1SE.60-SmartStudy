def test_student_cannot_access_admin_endpoints(client):
    # Register student
    client.post("/api/v1/auth/register", json={
        "email": "student_rbac@duytan.edu.vn",
        "full_name": "Student RBAC",
        "password": "Password123!",
        "role_name": "STUDENT"
    })
    login_res = client.post("/api/v1/auth/login", json={
        "email": "student_rbac@duytan.edu.vn",
        "password": "Password123!"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Student tries to access /api/v1/admin/users
    res = client.get("/api/v1/admin/users", headers=headers)
    assert res.status_code == 403
    assert "Operation not permitted" in res.json()["detail"]


def test_lecturer_cannot_access_admin_endpoints(client):
    # Admin provisions lecturer account (self-registration as LECTURER is forbidden)
    admin_login = client.post("/api/v1/auth/login", json={
        "email": "admin@smartstudy.edu.vn",
        "password": "Admin@123456"
    })
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}
    create_lec = client.post("/api/v1/admin/users", json={
        "email": "lecturer_rbac@duytan.edu.vn",
        "full_name": "Lecturer RBAC",
        "password": "Password123!",
        "role": "LECTURER"
    }, headers=admin_headers)
    assert create_lec.status_code == 201

    login_res = client.post("/api/v1/auth/login", json={
        "email": "lecturer_rbac@duytan.edu.vn",
        "password": "Password123!"
    })
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Lecturer tries to access /api/v1/admin/users
    res = client.get("/api/v1/admin/users", headers=headers)
    assert res.status_code == 403


def test_admin_can_access_admin_endpoints(client):
    # Login as seeded default admin
    login_res = client.post("/api/v1/auth/login", json={
        "email": "admin@smartstudy.edu.vn",
        "password": "Admin@123456"
    })
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Admin accesses /api/v1/admin/users
    res = client.get("/api/v1/admin/users", headers=headers)
    assert res.status_code == 200
    users = res.json()
    assert isinstance(users, list)
    assert len(users) >= 1
