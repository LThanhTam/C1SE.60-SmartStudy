def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _register_and_login(client, email: str, full_name: str, role_name: str = "STUDENT") -> dict:
    normalized_role = (role_name or "STUDENT").strip().upper()
    if normalized_role == "STUDENT":
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "full_name": full_name,
                "password": "Password@123",
                "role_name": "STUDENT",
            },
        )
        assert reg.status_code == 201
    else:
        adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
        reg = client.post(
            "/api/v1/admin/users",
            json={
                "email": email,
                "full_name": full_name,
                "password": "Password@123",
                "role": normalized_role,
            },
            headers=adm_headers,
        )
        assert reg.status_code == 201
    return _auth_headers(client, email, "Password@123")


def test_users_me_profile_update_validation_and_mass_assignment_protection(client):
    stu_headers = _register_and_login(client, "profile_stu@duytan.edu.vn", "Sinh Viên Test", "STUDENT")

    # GET /users/me returns expected fields and NEVER exposes hashed_password
    me_res = client.get("/api/v1/users/me", headers=stu_headers)
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["email"] == "profile_stu@duytan.edu.vn"
    assert me_data["full_name"] == "Sinh Viên Test"
    assert me_data["role"]["name"] == "STUDENT"
    assert me_data["is_active"] is True
    assert "created_at" in me_data
    assert "hashed_password" not in me_data

    # PATCH /users/me trims whitespace & updates allowed optional profile fields
    upd_res = client.patch(
        "/api/v1/users/me",
        json={
            "full_name": "   Nguyễn   Hoàng   Nam   ",
            "student_code": " 28211109999 ",
            "phone": " 0905123456 ",
            "department": "  Kỹ thuật Phần mềm CMU  ",
            # Malicious mass-assignment fields must be ignored completely
            "role": "ADMIN",
            "role_id": 1,
            "is_active": False,
            "id": "hacked-uuid",
            "hashed_password": "hacked-password",
            "email": "hacked@smartstudy.edu.vn",
        },
        headers=stu_headers,
    )
    assert upd_res.status_code == 200
    upd_data = upd_res.json()
    assert upd_data["full_name"] == "Nguyễn Hoàng Nam"
    assert upd_data["student_code"] == "28211109999"
    assert upd_data["phone"] == "0905123456"
    assert upd_data["department"] == "Kỹ thuật Phần mềm CMU"
    assert upd_data["role"]["name"] == "STUDENT"
    assert upd_data["role_id"] == me_data["role_id"]
    assert upd_data["is_active"] is True
    assert upd_data["id"] == me_data["id"]
    assert upd_data["email"] == "profile_stu@duytan.edu.vn"
    assert "hashed_password" not in upd_data

    # Re-fetch via GET /users/me confirms DB persistence
    me_after = client.get("/api/v1/users/me", headers=stu_headers).json()
    assert me_after["full_name"] == "Nguyễn Hoàng Nam"
    assert me_after["role"]["name"] == "STUDENT"

    # Invalid full_name (empty, 1 char, > 100 chars) -> 422
    for bad_name in ["   ", "A", "X" * 101]:
        bad_res = client.patch("/api/v1/users/me", json={"full_name": bad_name}, headers=stu_headers)
        assert bad_res.status_code == 422

    # Unauthenticated -> 401
    assert client.get("/api/v1/users/me").status_code == 401
    assert client.patch("/api/v1/users/me", json={"full_name": "Valid Name"}).status_code == 401


def test_course_visibility_isolation_and_enrollment_error_classification(client):
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    lec2_headers = _register_and_login(client, "iso_lec2@duytan.edu.vn", "Giảng viên 2", "LECTURER")
    fresh_stu_headers = _register_and_login(client, "fresh_stu@duytan.edu.vn", "Sinh viên Mới", "STUDENT")

    # Lecturer 1 creates CMU-SE 433; Lecturer 2 creates another course
    c433_res = client.post(
        "/api/v1/courses",
        json={"course_code": "CMU-SE 433", "title": "Software Process Quality Management"},
        headers=lec_headers,
    )
    assert c433_res.status_code == 201
    c433 = c433_res.json()
    assert len(c433["enrollment_code"]) == 6
    assert c433["enrollment_code"] == c433["enrollment_code"].upper()

    c_other_res = client.post(
        "/api/v1/courses",
        json={"course_code": "CMU-CS 316", "title": "Software Architecture"},
        headers=lec2_headers,
    )
    assert c_other_res.status_code == 201
    c_other = c_other_res.json()

    # 1. Unenrolled fresh student sees strictly [] (never all system courses)
    fresh_list = client.get("/api/v1/courses", headers=fresh_stu_headers)
    assert fresh_list.status_code == 200
    assert fresh_list.json() == []

    # 2. Lecturer 1 sees c433, NOT lec2's course
    lec1_ids = {c["id"] for c in client.get("/api/v1/courses", headers=lec_headers).json()}
    assert c433["id"] in lec1_ids
    assert c_other["id"] not in lec1_ids

    # 3. Admin sees ALL courses
    adm_ids = {c["id"] for c in client.get("/api/v1/courses", headers=adm_headers).json()}
    assert c433["id"] in adm_ids
    assert c_other["id"] in adm_ids

    # 4. Entering course_code (CMU-SE 433 or compact cmuse433) -> 400 clear guidance
    for mistaken in ["CMU-SE 433", "  cmu-se 433 ", "cmuse433"]:
        wrong_type = client.post(
            "/api/v1/courses/enroll",
            json={"enrollment_code": mistaken},
            headers=fresh_stu_headers,
        )
        assert wrong_type.status_code == 400
        assert "Bạn đang nhập Mã môn học" in wrong_type.json()["detail"]

    # 5. Non-existent enrollment code -> 404
    not_found = client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": "NOPE99"},
        headers=fresh_stu_headers,
    )
    assert not_found.status_code == 404
    assert "Mã ghi danh không chính xác" in not_found.json()["detail"]

    # 6. Valid 6-char code with whitespace/lowercase -> 200 & course immediately visible
    ok_enroll = client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": f"  {c433['enrollment_code'].lower()}  "},
        headers=fresh_stu_headers,
    )
    assert ok_enroll.status_code == 200
    assert ok_enroll.json()["id"] == c433["id"]

    fresh_after = client.get("/api/v1/courses", headers=fresh_stu_headers).json()
    assert [c["id"] for c in fresh_after] == [c433["id"]]

    # 7. Duplicate enrollment -> 409 Conflict
    dup_enroll = client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": c433["enrollment_code"]},
        headers=fresh_stu_headers,
    )
    assert dup_enroll.status_code == 409
    assert "Bạn đã tham gia môn học này rồi" in dup_enroll.json()["detail"]


def test_enrolled_students_returns_real_student_code_over_email_prefix(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-SE 451", "title": "MSSV Verification Course"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course = c_res.json()

    reg_res = client.post(
        "/api/v1/auth/register-student",
        json={
            "email": "nguyenvana_test@duytan.edu.vn",
            "full_name": "Nguyen Van A",
            "mssv": "28211101234",
            "password": "Password@123",
            "enrollment_code": course["enrollment_code"],
        },
    )
    assert reg_res.status_code == 201

    students_res = client.get(f"/api/v1/courses/{course['id']}/students", headers=lec_headers)
    assert students_res.status_code == 200
    matched = [s for s in students_res.json() if s["email"] == "nguyenvana_test@duytan.edu.vn"]
    assert len(matched) == 1
    assert matched[0]["mssv"] == "28211101234"


def test_public_verify_enrollment_code_without_auth(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    c_res = client.post(
        "/api/v1/courses/",
        json={
            "course_code": "CMU-VERIFY-101",
            "title": "Verification Flow Course",
            "semester": "Học kỳ hè - 2026",
        },
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course = c_res.json()
    enroll_code = course["enrollment_code"]

    # 1. Valid 6-char code with whitespace/lowercase succeeds WITHOUT Authorization header
    ok_res = client.post(
        "/api/v1/courses/verify-code",
        json={"enrollment_code": f"  {enroll_code.lower()}  "},
    )
    assert ok_res.status_code == 200
    data = ok_res.json()
    assert data["valid"] is True
    assert data["enrollment_code"] == enroll_code
    assert data["course_code"] == "CMU-VERIFY-101"
    assert data["title"] == "Verification Flow Course"
    assert data["semester"] == "Học kỳ hè - 2026"

    # 2. Typing course_code instead of enrollment_code returns 400 guidance
    course_code_res = client.post(
        "/api/v1/courses/verify-code",
        json={"enrollment_code": "CMU-VERIFY-101"},
    )
    assert course_code_res.status_code == 400
    assert "Bạn đang nhập Mã môn học" in course_code_res.json()["detail"]

    # 3. Nonexistent code returns 404
    missing_res = client.post(
        "/api/v1/courses/verify-code",
        json={"enrollment_code": "BAD999"},
    )
    assert missing_res.status_code == 404
    assert "Mã ghi danh không chính xác" in missing_res.json()["detail"]
