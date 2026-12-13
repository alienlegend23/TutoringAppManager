# this will just be a temporary file that i will use to run temporary tests so that my actual database is not affected

import pytest
from fastapi.testclient import TestClient
#testcleint is sort of a fake browser in fast api that works together with httpx and lets us send CRUD commans into the fastAPI app

import database #here i am not importing BB_PATH because i am swapping it our for my test cases
from main import app


@pytest.fixture #this reusable setup code that pytest wll run automatically before a test function executes
def client(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_tutoring.db" #these 2 lines are protecting my real db
    monkeypatch.setattr(database, "DB_PATH", test_db_path) #basically go into the database module and find the variable named DB_PATH and then temporarily point it to test_db_path instead of the real tutoring.db, when finished monkeypatch restores to the real tutoring.db

#running testclient = TestClient(app) without the with wont run lifespan meaning i wont have tables and every query will crash, but opening it as a test_client with, triggers the lifepan
    with TestClient(app) as test_client:
        yield test_client #also a pause to keep the server running


#when reunning the tests i dont want the results of test 1 to be populated so after running client each time whatever response is given is what is passed in my function below and client's response is the argument
#this has to be named test_ beacuse pytest will look for functions that begin with test_ at runtime, so any other prefix wont work
def test_create_get_student(client):
    payload = {
        "full_name": "     Thabo Mokoena    ", #the intentional extra white spaces are to test my feature of removing white spaces  in schemas.py
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": 250.0,
        "notes": "IEB exam prep"
    }


    create_response = client.post("/students", json = payload) ##when the http is sent then payload  dictionary is converted to a JSON
    assert create_response.status_code == 201 #the assert is checking the status code

    created = create_response.json()
    assert created["id"] == 1
    assert created["full_name"] == "Thabo Mokoena"
    assert created["hourly_rate"] == 250.0

    #double cheking to see if the data i have entered is the data i am getting back
    get_response = client.get("/students/1")
    assert get_response.status_code == 200
    assert get_response.json()["full_name"] == "Thabo Mokoena"


#this is getting a brand new empty testing db
def test_list_students(client):
    empty_response = client.get("/students")
    assert empty_response.status_code == 200
    assert empty_response.json() == [] #if the response is not empty then thabo leaked into our new db and it should fail

    #i am testing to see if the following can pass without notes
    client.post("/students", json = {
        "full_name": "student 1",
        "grade": "Grade 10",
        "subject": "Maths",
        "hourly_rate": 200.0
    })

    client.post("/students", json = {
            "full_name": "student 2",
            "grade": "Grade 9",
            "subject": "Physics",
            "hourly_rate": 280.0
        })

    list_response = client.get("/students")
    assert list_response.status_code == 200

    students = list_response.json()
    assert len(students) == 2
    assert students[0]["full_name"] == "student 1"
    assert students[1]["full_name"] == "student 2"

def test_update_student(client):
    create_response = client.post("/students", json = {
        "full_name": "Gabriel Jesu's",
        "grade": "grade 11",
        "subject": "maths",
        "hourly_rate": 220.2
    })
    student_id = create_response.json()["id"]

    update_response = client.put(f"/students/{student_id}", json={
        "full_name": "Liam O'Connor",
        "grade": "Grade 12",
        "subject": "Physical Sciences",
        "hourly_rate": 280.0,
        "notes": "Moved up a grade"
    })
    assert update_response.status_code == 200

    updated = update_response.json()
    assert updated["grade"] == "Grade 12"
    assert updated["subject"] == "Physical Sciences"
    assert updated["hourly_rate"] == 280.0
    assert updated["notes"] == "Moved up a grade"



def test_delete_student_and_not_found(client):
    create_response = client.post("/students", json={
        "full_name": "Temp Student",
        "grade": "Grade 10",
        "subject": "Mathematics",
        "hourly_rate": 180.0
    })
    student_id = create_response.json()["id"]

    delete_response = client.delete(f"/students/{student_id}")
    assert delete_response.status_code == 204
    assert delete_response.text == ""

    get_response = client.get(f"/students/{student_id}")
    assert get_response.status_code == 404
    assert get_response.json()["detail"] == "Student not found"

    delete_again_response = client.delete(f"/students/{student_id}")
    assert delete_again_response.status_code == 404


def test_invalid_student_returns_422(client):
    bad_payload = {
        "full_name": "   ",
        "grade": "Grade 12",
        "subject": "Mathematics",
        "hourly_rate": -50.0
    }

    response = client.post("/students", json=bad_payload)
    assert response.status_code == 422



