"""Search orchestration pipeline for MVP."""

from __future__ import annotations

import os

from django.db import transaction

from apps.businesses.adapters.google_places_adapter import GooglePlacesAdapter
from apps.businesses.adapters.local_business_adapter import LocalBusinessAdapter
from apps.businesses.adapters.base import BusinessSourceAdapter
from apps.businesses.models import SearchResult
from apps.businesses.services.dedupe import dedupe_businesses
from apps.parsing.services.prompt_parser import parse_prompt
from apps.search.models import SearchRun, SearchRunStatus


def run_search_pipeline(prompt: str) -> SearchRun:
    """
    Execute full MVP search flow:
    prompt -> parse -> fetch -> normalize -> dedupe -> persist.
    """
    with transaction.atomic():
        parsed_query = parse_prompt(prompt)
        search_run = SearchRun.objects.create(
            raw_prompt=prompt,
            parsed_query_json=parsed_query,
            status=SearchRunStatus.PENDING,
        )

        adapter = _build_adapter()
        normalized = adapter.search_businesses(parsed_query)
        deduped = dedupe_businesses(normalized)

        SearchResult.objects.bulk_create(
            [
                SearchResult(
                    search_run=search_run,
                    source=item.source,
                    source_id=item.source_id or "",
                    name=item.name,
                    category=item.category or "",
                    website=item.website or "",
                    phone=item.phone or "",
                    address=item.address or "",
                    city=item.city or "",
                    state=item.state or "",
                    country=item.country or "",
                    postal_code=item.postal_code or "",
                    rating=item.rating,
                    review_count=item.review_count,
                    source_url=item.source_url or "",
                    metadata_json=item.metadata_json or {},
                )
                for item in deduped
            ]
        )

        search_run.status = SearchRunStatus.COMPLETED
        search_run.save(update_fields=["status"])
        return search_run


def _build_adapter() -> BusinessSourceAdapter:
    """Choose Google Places when API key exists; fallback to OSM adapter."""
    if os.getenv("GOOGLE_PLACES_API_KEY"):
        return GooglePlacesAdapter()
    return LocalBusinessAdapter()
