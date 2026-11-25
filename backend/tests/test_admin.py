def test_admin_update_user_role(client):
    # Register student
    email = "rolechange@duytan.edu.vn"
    reg_res = client.post("/api/v1/auth/register", json={
        "email": email,
        "full_name": "Role Change User",
        "password": "Password123!",
        "role_name": "STUDENT"
    })
    user_id = reg_res.json()["id"]

    # Login as admin
    login_admin = client.post("/api/v1/auth/login", json={
        "email": "admin@smartstudy.edu.vn",
        "password": "Admin@123456"
    })
    admin_token = login_admin.json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Promote student to LECTURER
    update_res = client.put(
        f"/api/v1/admin/users/{user_id}/role",
        json={"role_name": "LECTURER"},
        headers=headers
    )
    assert update_res.status_code == 200
    assert update_res.json()["role"]["name"] == "LECTURER"


def test_admin_deactivate_and_activate_user(client):
    email = "statuschange@duytan.edu.vn"
    reg_res = client.post("/api/v1/auth/register", json={
        "email": email,
        "full_name": "Status User",
        "password": "Password123!",
        "role_name": "STUDENT"
    })
    user_id = reg_res.json()["id"]

    # Login as admin
    login_admin = client.post("/api/v1/auth/login", json={
        "email": "admin@smartstudy.edu.vn",
        "password": "Admin@123456"
    })
    admin_token = login_admin.json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Deactivate user
    deactivate_res = client.put(
        f"/api/v1/admin/users/{user_id}/status",
        json={"is_active": False},
        headers=headers
    )
    assert deactivate_res.status_code == 200
    assert deactivate_res.json()["is_active"] is False

    # Deactivated user attempts login -> 403 Forbidden
    login_fail = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Password123!"
    })
    assert login_fail.status_code == 403
    assert "Inactive account" in login_fail.json()["detail"]

    # Reactivate user
    reactivate_res = client.put(
        f"/api/v1/admin/users/{user_id}/status",
        json={"is_active": True},
        headers=headers
    )
    assert reactivate_res.status_code == 200
    assert reactivate_res.json()["is_active"] is True

    # User can login again
    login_ok = client.post("/api/v1/auth/login", json={
        "email": email,
        "password": "Password123!"
    })
    assert login_ok.status_code == 200
