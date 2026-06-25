"""Pydantic models for API responses."""

from typing import Any, Optional

from pydantic import BaseModel


class TestCase(BaseModel):
    """A public sample test case."""

    input: dict[str, Any]
    output: Optional[str]


class QuestionResponse(BaseModel):
    """Question payload returned by the API."""

    id: str
    title: str
    slug: str
    difficulty: str
    url: str
    tags: list[str]
    problem: str
    test_cases: list[TestCase]
    code_stub: str


class ErrorResponse(BaseModel):
    """Error payload returned by the API."""

    error: str
    detail: str
