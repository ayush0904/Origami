"""Business schemas shared across adapters and services."""

from __future__ import annotations

from pydantic import BaseModel, Field


class NormalizedBusiness(BaseModel):
    """Canonical business shape returned by source adapters."""

    name: str
    category: str | None = ""
    website: str | None = ""
    phone: str | None = ""
    address: str | None = ""
    city: str | None = ""
    state: str | None = ""
    country: str | None = "USA"
    postal_code: str | None = ""
    rating: float | None = Field(default=None, ge=0.0, le=5.0)
    review_count: int | None = Field(default=None, ge=0)
    source: str
    source_url: str | None = ""
    source_id: str | None = ""
    metadata_json: dict = Field(default_factory=dict)
