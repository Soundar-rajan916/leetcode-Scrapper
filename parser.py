"""Parse LeetCode question HTML and metadata."""

from __future__ import annotations

import json
import re
from typing import Any

from bs4 import BeautifulSoup, NavigableString, Tag


def _metadata(question: dict[str, Any]) -> dict[str, Any]:
    """Decode the LeetCode metadata JSON field."""

    raw = question.get("metaData") or "{}"
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def _param_names(question: dict[str, Any]) -> list[str]:
    """Return function parameter names from question metadata."""

    params = _metadata(question).get("params") or []
    return [param.get("name", f"param{i}") for i, param in enumerate(params)]


def _output_from_strong(strong: Tag) -> str | None:
    """Extract an output value next to a strong Output label."""

    text = ""
    for sibling in strong.next_siblings:
        if isinstance(sibling, Tag) and sibling.name in {"br", "strong"}:
            break
        text += sibling.get_text(" ", strip=True) if isinstance(sibling, Tag) else str(sibling)
    text = re.sub(r"^\s*:\s*", "", text).strip()
    return text or None


def _outputs_from_html(html: str) -> list[str]:
    """Extract expected outputs from rendered problem examples."""

    soup = BeautifulSoup(html or "", "html.parser")
    outputs: list[str] = []

    for strong in soup.find_all("strong"):
        if "output" in strong.get_text(" ", strip=True).lower():
            output = _output_from_strong(strong)
            if output:
                outputs.append(output)

    for pre in soup.find_all("pre"):
        text = pre.get_text("\n", strip=True)
        for match in re.finditer(r"Output\s*:\s*(.+)", text, flags=re.IGNORECASE):
            output = match.group(1).strip()
            if output not in outputs:
                outputs.append(output)

    return outputs


def parse_test_cases(question: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse public sample test cases from LeetCode question data."""

    names = _param_names(question)
    if not names:
        return []

    lines = [line.strip() for line in (question.get("exampleTestcases") or "").splitlines() if line.strip()]
    outputs = _outputs_from_html(question.get("content") or "")
    cases: list[dict[str, Any]] = []

    for index in range(0, len(lines), len(names)):
        group = lines[index : index + len(names)]
        if len(group) != len(names):
            continue
        cases.append({"input": dict(zip(names, group)), "output": outputs[len(cases)] if len(cases) < len(outputs) else None})

    return cases


def clean_html(html: str) -> str:
    """Convert LeetCode HTML content to readable plain text."""

    soup = BeautifulSoup(html or "", "html.parser")
    for code in soup.find_all("code"):
        code.replace_with(NavigableString(f"`{code.get_text()}`"))
    for strong in soup.find_all("strong"):
        strong.replace_with(NavigableString(f"**{strong.get_text(strip=True)}**"))
    text = soup.get_text("\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def get_code_stub(question: dict[str, Any], lang: str) -> str:
    """Return the requested starter code snippet with sensible fallbacks."""

    snippets = question.get("codeSnippets") or []
    wanted = lang.lower()

    for snippet in snippets:
        if str(snippet.get("lang", "")).lower() == wanted:
            return snippet.get("code") or ""

    for snippet in snippets:
        snippet_lang = str(snippet.get("lang", "")).lower()
        if wanted in snippet_lang or snippet_lang in wanted:
            return snippet.get("code") or ""

    if snippets:
        first = snippets[0]
        return f"# Requested language '{lang}' not found. Showing {first.get('lang', 'first available')} stub.\n{first.get('code') or ''}"
    return ""
