"""Base adapter contracts for business search providers."""

from __future__ import annotations

from typing import Protocol

from apps.businesses.schemas import NormalizedBusiness


class BusinessSourceAdapter(Protocol):
    """Protocol for pluggable local business data providers."""

    def search_businesses(self, parsed_query: dict) -> list[NormalizedBusiness]:
        """Fetch and normalize business results for a parsed query."""
