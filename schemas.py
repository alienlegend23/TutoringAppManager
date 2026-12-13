from pydantic import BaseModel, ConfigDict, Field

class StudentBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str = Field(min_lenght)