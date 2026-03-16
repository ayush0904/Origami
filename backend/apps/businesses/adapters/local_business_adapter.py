"""Local business adapter using OpenStreetMap Nominatim."""

from __future__ import annotations

import json
import logging
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from apps.businesses.schemas import NormalizedBusiness

logger = logging.getLogger(__name__)


class LocalBusinessAdapter:
    """Adapter that fetches real businesses via Nominatim search."""

    source_name = "openstreetmap_nominatim"
    base_url = "https://nominatim.openstreetmap.org/search"

    def search_businesses(self, parsed_query: dict) -> list[NormalizedBusiness]:
        industry = (parsed_query.get("industry") or "").strip()
        location = parsed_query.get("location", {})
        city = (location.get("city") or "").strip()
        country = (location.get("country") or "USA").strip()
        limit = int(parsed_query.get("limit", 50))

        query_parts = [part for part in [industry, city, country] if part]
        if not query_parts:
            return []
        query = ", ".join(query_parts)

        raw_results = self._fetch_nominatim(query=query, limit=min(limit, 50))
        normalized: list[NormalizedBusiness] = []
        for item in raw_results:
            business = self._normalize_result(item)
            if business:
                normalized.append(business)
        return normalized

    def _fetch_nominatim(self, query: str, limit: int) -> list[dict]:
        params = urlencode(
            {
                "q": query,
                "format": "jsonv2",
                "addressdetails": 1,
                "extratags": 1,
                "namedetails": 1,
                "limit": limit,
            }
        )
        request = Request(
            f"{self.base_url}?{params}",
            headers={
                "User-Agent": "AI-Local-Business-Finder-MVP/1.0",
                "Accept": "application/json",
            },
        )
        try:
            with urlopen(request, timeout=15) as response:
                body = response.read().decode("utf-8")
                return json.loads(body)
        except Exception as exc:  # pragma: no cover
            logger.warning("Nominatim request failed: %s", exc)
            return []

    def _normalize_result(self, item: dict) -> NormalizedBusiness | None:
        address = item.get("address", {})
        display_name = item.get("display_name", "")
        name = (
            item.get("name")
            or item.get("namedetails", {}).get("name")
            or display_name.split(",")[0].strip()
        )
        if not name:
            return None

        osm_type = item.get("osm_type", "")
        osm_id = item.get("osm_id", "")
        source_url = f"https://www.openstreetmap.org/{osm_type}/{osm_id}" if osm_type and osm_id else ""
        extratags = item.get("extratags", {})

        house_number = address.get("house_number", "")
        road = address.get("road", "")
        address_line = " ".join([piece for piece in [house_number, road] if piece]).strip()

        return NormalizedBusiness(
            name=name,
            category=item.get("type", "").replace("_", " ").title(),
            website=extratags.get("website") or extratags.get("contact:website") or "",
            phone=extratags.get("phone") or extratags.get("contact:phone") or "",
            address=address_line,
            city=address.get("city") or address.get("town") or address.get("village") or "",
            state=address.get("state") or "",
            country=address.get("country") or "",
            postal_code=address.get("postcode") or "",
            rating=None,
            review_count=None,
            source=self.source_name,
            source_url=source_url,
            source_id=f"{osm_type}-{osm_id}" if osm_type and osm_id else "",
            metadata_json={
                "lat": item.get("lat"),
                "lon": item.get("lon"),
                "class": item.get("class"),
                "raw_display_name": display_name,
            },
        )
