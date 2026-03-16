"""Prompt parsing service for search requests."""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError

logger = logging.getLogger(__name__)

DEFAULT_COUNTRY = "USA"
DEFAULT_LIMIT = 50
DEFAULT_ENTITY_TYPE = "local_business"

PROMPT_PARSE_INSTRUCTIONS = """
You convert user lead-gen prompts into strict JSON for local business search.
Return only JSON, with this shape:
{
  "entity_type": "local_business",
  "industry": "dentist",
  "location": {
    "city": "Chicago",
    "state": null,
    "country": "USA"
  },
  "filters": {
    "min_rating": 4.5,
    "min_reviews": 20
  },
  "limit": 50
}

Rules:
- Always set entity_type to "local_business"
- If unknown fields are missing, use null or safe defaults
- Keep limit between 1 and 200
- Do not add extra keys
""".strip()


class LocationSchema(BaseModel):
    """Location component of a parsed query."""

    city: str | None = None
    state: str | None = None
    country: str | None = DEFAULT_COUNTRY


class FilterSchema(BaseModel):
    """Structured filter values from natural language."""

    min_rating: float | None = Field(default=None, ge=0.0, le=5.0)
    min_reviews: int | None = Field(default=None, ge=0)


class ParsedPromptSchema(BaseModel):
    """Top-level normalized parsed query schema."""

    model_config = ConfigDict(extra="forbid")

    entity_type: str = DEFAULT_ENTITY_TYPE
    industry: str | None = None
    location: LocationSchema = Field(default_factory=LocationSchema)
    filters: FilterSchema = Field(default_factory=FilterSchema)
    limit: int = Field(default=DEFAULT_LIMIT, ge=1, le=200)


def parse_prompt(raw_prompt: str, model: str = "gpt-4o-mini") -> dict[str, Any]:
    """
    Parse a free-text business search prompt into validated structured filters.

    The parser uses OpenAI when configured and falls back to deterministic regex
    parsing for resilience in local/dev environments.
    """
    logger.info("Prompt parser received raw prompt: %s", raw_prompt)

    parsed_payload: dict[str, Any]
    try:
        parsed_payload = _parse_with_openai(raw_prompt, model=model)
    except Exception as exc:  # pragma: no cover - defensive fallback path
        logger.warning("OpenAI parse failed; using fallback parser. Error: %s", exc)
        parsed_payload = _fallback_parse(raw_prompt)

    validated = _validate_with_defaults(parsed_payload)
    logger.info("Prompt parser structured output: %s", validated.model_dump())
    return validated.model_dump()


def _parse_with_openai(raw_prompt: str, model: str) -> dict[str, Any]:
    """Parse prompt with OpenAI and return JSON payload."""
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not configured")

    client = OpenAI()
    completion = client.chat.completions.create(
        model=model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": PROMPT_PARSE_INSTRUCTIONS},
            {"role": "user", "content": raw_prompt},
        ],
    )

    content = completion.choices[0].message.content
    if not content:
        raise ValueError("OpenAI returned empty content")
    return json.loads(content)


def _validate_with_defaults(payload: dict[str, Any]) -> ParsedPromptSchema:
    """Validate payload and enforce MVP-safe defaults."""
    try:
        parsed = ParsedPromptSchema.model_validate(payload)
    except ValidationError:
        logger.exception("Prompt schema validation failed. Falling back to defaults.")
        parsed = ParsedPromptSchema.model_validate(_fallback_parse(""))

    if not parsed.entity_type:
        parsed.entity_type = DEFAULT_ENTITY_TYPE
    if not parsed.location.country:
        parsed.location.country = DEFAULT_COUNTRY
    if not parsed.limit:
        parsed.limit = DEFAULT_LIMIT
    return parsed


def _fallback_parse(raw_prompt: str) -> dict[str, Any]:
    """
    Deterministic parser for local development and API fallback.

    This is intentionally simple for MVP and can be replaced by stronger NLP
    logic in future iterations.
    """
    prompt = raw_prompt.lower()
    industry = _extract_industry(prompt)
    city = _extract_city(raw_prompt)
    min_rating = _extract_min_rating(prompt)
    min_reviews = _extract_min_reviews(prompt)

    return {
        "entity_type": DEFAULT_ENTITY_TYPE,
        "industry": industry,
        "location": {
            "city": city,
            "state": None,
            "country": DEFAULT_COUNTRY,
        },
        "filters": {
            "min_rating": min_rating,
            "min_reviews": min_reviews,
        },
        "limit": DEFAULT_LIMIT,
    }


def _extract_industry(prompt: str) -> str | None:
    industry_patterns = [
        r"find\s+([a-z\s]+?)\s+in\s+[a-z\s]+",
        r"([a-z\s]+?)\s+in\s+[a-z\s]+",
    ]
    for pattern in industry_patterns:
        match = re.search(pattern, prompt)
        if match:
            return match.group(1).strip()
    return None


def _extract_city(raw_prompt: str) -> str | None:
    match = re.search(r"\bin\s+([A-Za-z\s]+?)(?:\s+with|\s*$)", raw_prompt)
    if match:
        return match.group(1).strip()
    return None


def _extract_min_rating(prompt: str) -> float | None:
    match = re.search(r"(\d(?:\.\d+)?)\+?\s*rating", prompt)
    if match:
        return float(match.group(1))
    return None


def _extract_min_reviews(prompt: str) -> int | None:
    match = re.search(r"(?:at least\s+)?(\d+)\+?\s*reviews?", prompt)
    if match:
        return int(match.group(1))
    return None
