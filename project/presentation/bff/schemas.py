from datetime import date
from typing import List

from pydantic import BaseModel, Field, field_validator

from project.services.program import CITY_PATTERN, DEFAULT_CITY


class ErrorResponse(BaseModel):
    name: str
    message: str


class FieldError(BaseModel):
    loc: List[str]
    msg: str


class ValidationErrorResponse(ErrorResponse):
    errors: List[FieldError]


class ProgramParams(BaseModel):
    city: str = Field(default=DEFAULT_CITY, max_length=100, pattern=CITY_PATTERN)

    @field_validator("city", mode="before")
    @classmethod
    def _normalize(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class ProgramMovie(BaseModel):
    name: str
    times: List[str]


class ProgramDay(BaseModel):
    date: date
    movies: List[ProgramMovie]


class ProgramResponse(BaseModel):
    city: str
    url: str
    ical_url: str
    days: List[ProgramDay]
