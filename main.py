"""FastAPI app for fetching LeetCode questions."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from fetcher import choose_problem, fetch_problem_list, fetch_question_detail
from models import ErrorResponse, QuestionResponse
from parser import clean_html, get_code_stub, parse_test_cases
from topic_map import supported_topics, topic_to_slug

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = FastAPI(title="LeetCode Question Fetcher API")
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    """Return all HTTP errors in the requested error shape."""

    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail, "detail": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    """Return validation errors in the requested error shape."""

    return JSONResponse(status_code=422, content={"error": "Validation error", "detail": str(exc)})


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(_: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Return rate limit errors in the requested error shape."""

    return JSONResponse(status_code=429, content={"error": "Rate limit exceeded", "detail": str(exc.detail)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    """Return unexpected errors in the requested error shape."""

    logging.exception("Unhandled error")
    return JSONResponse(status_code=500, content={"error": "Internal server error", "detail": str(exc)})


@app.get("/health")
async def health() -> dict[str, str]:
    """Return API health."""

    return {"status": "ok"}


@app.get("/topics")
async def topics() -> dict[str, list[str]]:
    """Return all supported topic strings."""

    return {"topics": supported_topics()}


@app.get("/question", response_model=QuestionResponse, responses={404: {"model": ErrorResponse}})
@limiter.limit("10/minute")
async def question(request: Request, topic: str, difficulty: str, lang: str = "python3") -> dict[str, Any]:
    """Fetch a random free LeetCode question by topic and difficulty."""

    normalized_difficulty = difficulty.capitalize()
    if normalized_difficulty not in {"Easy", "Medium", "Hard"}:
        raise HTTPException(status_code=422, detail="difficulty must be Easy, Medium, or Hard")

    tag_slug = topic_to_slug(topic)
    problems = await asyncio.to_thread(fetch_problem_list, tag_slug, normalized_difficulty)
    if not problems:
        raise HTTPException(status_code=404, detail=f"No problems found for topic {topic} with difficulty {normalized_difficulty}")

    chosen = choose_problem(problems)
    detail = await asyncio.to_thread(fetch_question_detail, chosen["titleSlug"])
    logging.info("question request topic=%s difficulty=%s title=%s", topic, normalized_difficulty, detail["title"])

    return {
        "id": detail["questionId"],
        "title": detail["title"],
        "slug": detail["titleSlug"],
        "difficulty": detail["difficulty"],
        "url": f"https://leetcode.com/problems/{detail['titleSlug']}/",
        "tags": [tag["name"] for tag in detail.get("topicTags") or []],
        "problem": clean_html(detail.get("content") or ""),
        "test_cases": parse_test_cases(detail),
        "code_stub": get_code_stub(detail, lang),
    }
