def test_sessions_crud_and_ordering(client):
    student_res = client.post("/students", json={
        "full_name": "Thabo Mokoena",
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": 250.0
    })
    student_id = student_res.json()["id"]

    older_res = client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-10",
        "duration_hours": 1.5,
        "topic": "  Algebra revision  ",
        "notes": "Covered quadratics"
    })
    assert older_res.status_code == 201
    assert older_res.json()["topic"] == "Algebra revision"
    assert older_res.json()["student_id"] == student_id

    newer_res = client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 2.0,
        "topic": "Calculus derivatives"
    })
    assert newer_res.status_code == 201
    newer_session_id = newer_res.json()["id"]

    list_res = client.get(f"/students/{student_id}/sessions")
    assert list_res.status_code == 200
    sessions = list_res.json()
    assert len(sessions) == 2
    assert sessions[0]["session_date"] == "2026-12-14"
    assert sessions[1]["session_date"] == "2026-12-10"

    delete_res = client.delete(f"/sessions/{newer_session_id}")
    assert delete_res.status_code == 204
    assert delete_res.text == ""

    delete_again_res = client.delete(f"/sessions/{newer_session_id}")
    assert delete_again_res.status_code == 404




def test_session_errors(client):
    missing_student_res = client.post("/students/999/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 1.0,
        "topic": "Trigonometry"
    })
    assert missing_student_res.status_code == 404

    student_res = client.post("/students", json={
        "full_name": "Naledi Khumalo",
        "grade": "Grade 11",
        "subject": "Physical Sciences",
        "hourly_rate": 280.0
    })
    student_id = student_res.json()["id"]

    bad_hours_res = client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 0,
        "topic": "Newton's Laws"
    })
    assert bad_hours_res.status_code == 422





#testing the session for errors
def test_marks_crud_ordering_and_validation(client):
    student_res = client.post("/students", json={
        "full_name": "Sipho Dlamini",
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": 250.0
    })
    student_id = student_res.json()["id"]

    later_res = client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "Term 2 Exam",
        "score": 45.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-14"
    })
    assert later_res.status_code == 201
    later_mark_id = later_res.json()["id"]

    earlier_res = client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "  Term 1 Test  ",
        "score": 35.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-01"
    })
    assert earlier_res.status_code == 201
    assert earlier_res.json()["assessment_name"] == "Term 1 Test"

    list_res = client.get(f"/students/{student_id}/marks")
    assert list_res.status_code == 200
    marks = list_res.json()
    assert len(marks) == 2
    assert marks[0]["assessment_date"] == "2026-12-01"
    assert marks[1]["assessment_date"] == "2026-12-14"

    impossible_score_res = client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "Impossible Quiz",
        "score": 55.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-14"
    })
    assert impossible_score_res.status_code == 422

    missing_student_res = client.post("/students/999/marks", json={
        "assessment_name": "Ghost Test",
        "score": 40.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-14"
    })
    assert missing_student_res.status_code == 404

    delete_res = client.delete(f"/marks/{later_mark_id}")
    assert delete_res.status_code == 204
    assert delete_res.text == ""

    delete_again_res = client.delete(f"/marks/{later_mark_id}")
    assert delete_again_res.status_code == 404


def test_delete_student_cascades_sessions_and_marks(client):
    student_res = client.post("/students", json={
        "full_name": "Cascade Student",
        "grade": "Grade 10",
        "subject": "Physical Sciences",
        "hourly_rate": 200.0
    })
    student_id = student_res.json()["id"]

    session_res = client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 1.0,
        "topic": "Waves and Sound"
    })
    session_id = session_res.json()["id"]

    mark_res = client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "Class Test 1",
        "score": 20.0,
        "max_score": 25.0,
        "assessment_date": "2026-12-14"
    })
    mark_id = mark_res.json()["id"]

    delete_student_res = client.delete(f"/students/{student_id}")
    assert delete_student_res.status_code == 204

    assert client.delete(f"/sessions/{session_id}").status_code == 404
    assert client.delete(f"/marks/{mark_id}").status_code == 404


    #testing the dashboard
def test_student_progress_and_trends(client):
    assert client.get("/students/999/progress").status_code == 404

    student_res = client.post("/students", json={
        "full_name": "Thabo Mokoena",
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": 250.0
    })
    student_id = student_res.json()["id"]

    empty_progress = client.get(f"/students/{student_id}/progress").json()
    assert empty_progress["total_sessions"] == 0
    assert empty_progress["total_hours"] == 0.0
    assert empty_progress["total_earnings"] == 0.0
    assert empty_progress["average_percentage"] is None
    assert empty_progress["score_trend"] == "insufficient data"

    client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-10",
        "duration_hours": 1.5,
        "topic": "Functions"
    })
    client.post(f"/students/{student_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 2.0,
        "topic": "Calculus"
    })
    client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "Test 1",
        "score": 30.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-01"
    })

    one_mark_progress = client.get(f"/students/{student_id}/progress").json()
    assert one_mark_progress["total_sessions"] == 2
    assert one_mark_progress["total_hours"] == 3.5
    assert one_mark_progress["total_earnings"] == 875.0
    assert one_mark_progress["average_percentage"] == 60.0
    assert one_mark_progress["score_trend"] == "insufficient data"

    client.post(f"/students/{student_id}/marks", json={
        "assessment_name": "Test 2",
        "score": 40.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-14"
    })

    final_progress = client.get(f"/students/{student_id}/progress").json()
    assert final_progress["total_assessments"] == 2
    assert final_progress["average_percentage"] == 70.0
    assert final_progress["score_trend"] == "improving"


def test_dashboard_summary(client):
    empty_res = client.get("/dashboard")
    assert empty_res.status_code == 200
    empty_data = empty_res.json()
    assert empty_data["total_students"] == 0
    assert empty_data["total_hours"] == 0.0
    assert empty_data["total_earnings"] == 0.0
    assert empty_data["overall_average_percentage"] is None
    assert empty_data["students"] == []

    s1_id = client.post("/students", json={
        "full_name": "Student One",
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": 250.0
    }).json()["id"]

    s2_id = client.post("/students", json={
        "full_name": "Student Two",
        "grade": "Grade 11",
        "subject": "Physical Sciences",
        "hourly_rate": 300.0
    }).json()["id"]

    client.post(f"/students/{s1_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 2.0,
        "topic": "Calculus"
    })
    client.post(f"/students/{s2_id}/sessions", json={
        "session_date": "2026-12-14",
        "duration_hours": 1.5,
        "topic": "Electricity"
    })

    client.post(f"/students/{s1_id}/marks", json={
        "assessment_name": "Quiz 1",
        "score": 40.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-01"
    })
    client.post(f"/students/{s1_id}/marks", json={
        "assessment_name": "Quiz 2",
        "score": 30.0,
        "max_score": 50.0,
        "assessment_date": "2026-12-14"
    })

    dash = client.get("/dashboard").json()
    assert dash["total_students"] == 2
    assert dash["total_sessions"] == 2
    assert dash["total_hours"] == 3.5
    assert dash["total_earnings"] == 950.0
    assert dash["overall_average_percentage"] == 70.0
    assert len(dash["students"]) == 2
    assert dash["students"][0]["score_trend"] == "declining"
    assert dash["students"][1]["average_percentage"] is None



