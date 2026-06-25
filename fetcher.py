"""LeetCode GraphQL fetching logic."""

from __future__ import annotations

import logging
import os
import random
from typing import Any

import requests
from fastapi import HTTPException


GRAPHQL_URL = "https://leetcode.com/graphql"
HEADERS = {
    "Content-Type": "application/json",
    "Referer": "https://leetcode.com",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
    "x-csrftoken": "fetch",
    "Cookie": "csrftoken=fetch",
}

PROBLEM_LIST_QUERY = """
query problemsetQuestionList($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) {
  problemsetQuestionList: questionList(
    categorySlug: $categorySlug
    limit: $limit
    skip: $skip
    filters: $filters
  ) {
    questions: data {
      titleSlug
      title
      difficulty
      isPaidOnly
    }
  }
}
"""

QUESTION_DETAIL_QUERY = """
query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionId
    title
    titleSlug
    difficulty
    content
    topicTags { name slug }
    codeSnippets { lang code }
    sampleTestCase
    exampleTestcases
    metaData
  }
}
"""


def _ssl_verify_setting() -> bool | str:
    """Return the requests SSL verify setting from environment."""

    ca_bundle = os.getenv("LEETCODE_CA_BUNDLE")
    if ca_bundle:
        return ca_bundle

    verify = os.getenv("LEETCODE_SSL_VERIFY", "true").strip().lower()
    return verify not in {"0", "false", "no", "off"}


def _post_graphql(query: str, variables: dict[str, Any]) -> dict[str, Any]:
    """Send a GraphQL request to LeetCode and normalize upstream errors."""

    verify = _ssl_verify_setting()
    try:
        response = requests.post(
            GRAPHQL_URL,
            headers=HEADERS,
            json={"query": query, "variables": variables},
            timeout=20,
            verify=verify,
        )
    except requests.RequestException as exc:
        logging.exception("LeetCode request failed verify=%r", verify)
        raise HTTPException(status_code=503, detail="LeetCode API unavailable, try again") from exc

    if response.status_code == 403:
        raise HTTPException(status_code=503, detail="LeetCode API unavailable, try again")
    if response.status_code >= 400:
        logging.error("LeetCode HTTP error %s: %s", response.status_code, response.text[:500])
        raise HTTPException(status_code=502, detail="Upstream error")

    payload = response.json()
    if payload.get("errors"):
        logging.error("LeetCode GraphQL errors: %s", payload["errors"])
        raise HTTPException(status_code=502, detail="Upstream error")
    return payload


def fetch_problem_list(tag_slug: str, difficulty: str, limit: int = 50) -> list[dict[str, Any]]:
    """Fetch free LeetCode problems by tag and difficulty."""

    payload = _post_graphql(
        PROBLEM_LIST_QUERY,
        {
            "categorySlug": "",
            "limit": limit,
            "skip": 0,
            "filters": {"tags": [tag_slug], "difficulty": difficulty.upper()},
        },
    )
    questions = payload.get("data", {}).get("problemsetQuestionList", {}).get("questions") or []
    return [question for question in questions if not question.get("isPaidOnly")]


def choose_problem(problems: list[dict[str, Any]]) -> dict[str, Any]:
    """Choose a random problem from the first twenty results."""

    if not problems:
        raise ValueError("no problems to choose from")
    return random.choice(problems[:20])


def fetch_question_detail(title_slug: str) -> dict[str, Any]:
    """Fetch detailed question data from LeetCode."""

    payload = _post_graphql(QUESTION_DETAIL_QUERY, {"titleSlug": title_slug})
    question = payload.get("data", {}).get("question")
    if not question:
        raise HTTPException(status_code=502, detail="Upstream error")
    return question
