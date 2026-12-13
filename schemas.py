from pydantic import BaseModel, ConfigDict, Field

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

class StudentRespond(StudentBase):
    id: int
    created_at: str