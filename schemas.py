from pydantic import BaseModel, ConfigDict, Field, model_validator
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


#SESSION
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


#MARKS
class MarkBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace = True)

    assessment_name: str = Field(min_length = 1)
    score: float = Field (ge = 0)
    max_score: float = Field(gt = 0)
    assessment_date: date

    #pydantic validation
    @model_validator(mode = "after") #using this to compare the fields against each other, after each individual field has been passed then convert it to its real python type 
    def validate_score_not_greater_than_max(self):
        if self.score > self.max_score:
            raise ValueError ("Score cannot be greater than max score")
        return self #caused an error because i used mode after and returned None, always return self


class MarkCreate(MarkBase):
    pass


class MarkResponse(MarkBase):
    id: int
    student_id: int
    created_at: str



#ANALYTICS information

class StudentProgressResponse(BaseModel):
    student_id: int
    full_name: str
    subject: str
    hourly_rate: float
    total_sessions: int
    total_hours: float
    total_earnings: float
    total_assessments: int
    average_percentage: float | None
    score_trend: str


class DashboardSummaryResponse(BaseModel):
    total_students: int
    total_sessions: int
    total_hours: float
    total_earnings: float
    overall_average_percentage: float | None
    students: list[StudentProgressResponse]

