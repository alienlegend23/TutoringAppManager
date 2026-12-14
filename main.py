from contextlib import asynccontextmanager
from fastapi import FastAPI, status, HTTPException, Response
import database
from schemas import StudentCreate, StudentResponse, StudentUpdate

from schemas import (
    DashboardSummaryResponse,
    StudentProgressResponse,
    MarkCreate,
    MarkResponse,
    SessionCreate,
    SessionResponse,
    StudentCreate,
    StudentResponse,
    StudentUpdate
)

import analytics
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# the code here underneath is ascyncronouse meaning it is allowed to pause while the server does some task, i am setting it up to make sure that the server remains open until i shut it down 
# the '@asynccontentmanager' and the word 'yield' are the words taking care of the opneing and remaining open of the server together with the closing/shutting down of the server
@asynccontextmanager 
async def lifespan(app: FastAPI): #this code will take in an app that has a fastAPI and the keyword "async" is to show that this is a function that allows asyncronous behaviour
    database.init_db()
    yield 


#this is the code that actually builds the app and calles it "app"
app = FastAPI(title = "Tutoring App API", lifespan=lifespan) 
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def serve_home():
    return FileResponse(STATIC_DIR / "index.html")


# when the new student is created then the function to create studen endpoint is automatically run 
@app.post("/students", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student_endpoint(student: StudentCreate):
    created_student = database.create_student(
        full_name = student.full_name,
        grade = student.grade,
        subject = student.subject,
        hourly_rate = student.hourly_rate,
        notes = student.notes
    )

    return created_student
#the function above creates a new student and then hands it over to a fastAPI to verify if its the actual format we defined in the schemas file blueprint and
#then the returned its a what the fastAPi turns into a JSON file that is sent back this time with an ID and the created time with a 201 stamp meaning everything is okay and something was created 


# this is sort of a getter similar to the post function and it should call on the fastAPI to return information about the students hence its using the database.get_all_students function and then reads it 
# this is being sent to the same place as the post function at the "/students" path
@app.get("/students", response_model = list[StudentResponse])
def list_students_endpoint():
    students = database.get_all_students()
    return students


#this is simply conneting to the database to the same students table and get for me ths student with the id that is passed as the input and return to me information about that student
#the request comes with the id and FastAPI extracts the student id from the URL and then converts it to an int and passes it into the function and fastAPi has built in measures to refuse text and other  things that are not an integer
@app.get("/students/{student_id}", response_model=StudentResponse)
def get_student_endpoint(student_id: int):
    student = database.get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found"
        )

    return student

#updating or rplace in CRUD
@app.put("/students/{student_id}", response_model = StudentResponse)
def update_student_endpoint(student_id: int, student: StudentUpdate):
    updated_student = database.update_student (
        student_id = student_id,
        full_name = student.full_name,
        grade = student.grade,
        subject = student.subject,
        hourly_rate= student.hourly_rate,
        notes = student.notes
    )

    if updated_student is None:
        raise HTTPException (
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found"
        )

    return updated_student


@app.delete("/students/{student_id}", status_code = status.HTTP_204_NO_CONTENT)
def delete_student_endpoint(student_id: int):
    deleted = database.delete_student(student_id)

    if deleted is False:
        raise HTTPException (
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found"
        )
    
    return Response (status_code = status.HTTP_204_NO_CONTENT)

#ADDING NEW SESSION ENDPOINTS
@app.post(
    "/students/{student_id}/sessions",
    response_model = SessionResponse,
    status_code = status.HTTP_201_CREATED
)

def create_session_endpoint(student_id: int, session: SessionCreate):
    student = database.get_student_by_id(student_id)

    #raising an exception to stop the server from crashing if invalide student ins entered
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = "student not found"
        )

    created_session = database.create_session(
        student_id = student_id,
        session_date = session.session_date.isoformat(),
        duration_hours = session.duration_hours,
        topic = session.topic,
        notes = session.notes
    )
    return created_session


@app.get("/students/{student_id}/sessions", response_model=list[SessionResponse])
def list_sessions_endpoint(student_id: int):
    student = database.get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Student not found"
        )

    sessions = database.get_sessions_for_student(student_id)
    return sessions


@app.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session_endpoint(session_id: int):
    deleted = database.delete_session(session_id)

    if deleted is False:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Session not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)



#Endpoints for marks
@app.post(
    "/students/{student_id}/marks",
    response_model = MarkResponse,
    status_code=status.HTTP_201_CREATED
)
def create_mark_endpoint(student_id: int, mark: MarkCreate):
    student = database.get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    created_mark = database.create_mark(
        student_id = student_id,
        assessment_name = mark.assessment_name,
        score= mark.score,
        max_score =mark.max_score,
        assessment_date = mark.assessment_date.isoformat()
    )
    return created_mark


@app.get("/students/{student_id}/marks", response_model=list[MarkResponse])
def list_marks_endpoint(student_id: int):
    student = database.get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    marks = database.get_marks_for_student(student_id)
    return marks


@app.delete("/marks/{mark_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_mark_endpoint(mark_id: int):
    deleted = database.delete_mark(mark_id)

    if deleted is False:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = "Mark not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)



@app.get("/students/{student_id}/progress", response_model=StudentProgressResponse)
def get_student_progress_endpoint(student_id: int):
    student = database.get_student_by_id(student_id)

    if student is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    sessions = database.get_sessions_for_student(student_id)
    marks = database.get_marks_for_student(student_id)

    progress = analytics.calculate_student_progress(student, sessions, marks)
    return progress


@app.get("/dashboard", response_model=DashboardSummaryResponse)
def get_dashboard_endpoint():
    students = database.get_all_students()

    student_progress_list = []
    for student in students:
        sessions = database.get_sessions_for_student(student["id"])
        marks = database.get_marks_for_student(student["id"])
        progress = analytics.calculate_student_progress(student, sessions, marks)
        student_progress_list.append(progress)

    dashboard = analytics.calculate_dashboard_summary(student_progress_list)
    return dashboard

