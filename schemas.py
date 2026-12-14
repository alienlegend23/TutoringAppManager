from pydantic import BaseModel, ConfigDict, Field
from datetime import date

class StudentBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_length=1)
    grade: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    hourly_rate: float = Field(ge=0)
    notes: str = Field(default="")


class StudentCreate(StudentBase):
    pass 

class StudentUpdate(StudentBase):
    pass 

class StudentResponse(StudentBase):
    id: int
    created_at: str


class SessionBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)
    session_date: date #still taking in date even though it is a string but i cant take in text here to avoid a user typying "yester" or some meaningless value, so i want the users date to be valudated in pydantic
    duration_hours: float = Field(gt = 0)
    topic: str = Field(min_length = 1)
    notes: str = Field(default = "")

class SessionCreate(SessionBase):
    pass

class SessionResponse(SessionBase):
    id: int
    student_id: int
    created_at: str
