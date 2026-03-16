"""Google Places adapter for live local business search."""

from __future__ import annotations

import json
import logging
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from apps.businesses.schemas import NormalizedBusiness

logger = logging.getLogger(__name__)


class GooglePlacesAdapter:
    """Fetch businesses from Google Places Text Search + Place Details."""

    text_search_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    details_url = "https://maps.googleapis.com/maps/api/place/details/json"
    source_name = "google_places"

    def __init__(self) -> None:
        self.api_key = os.getenv("GOOGLE_PLACES_API_KEY", "").strip()

    def search_businesses(self, parsed_query: dict) -> list[NormalizedBusiness]:
        if not self.api_key:
            return []

        industry = (parsed_query.get("industry") or "").strip()
        location = parsed_query.get("location", {})
        city = (location.get("city") or "").strip()
        country = (location.get("country") or "USA").strip()
        filters = parsed_query.get("filters", {})
        min_rating = filters.get("min_rating")
        min_reviews = filters.get("min_reviews")
        limit = int(parsed_query.get("limit", 50))

        query = ", ".join([piece for piece in [industry, city, country] if piece])
        if not query:
            return []

        raw_places = self._text_search(query=query)
        normalized: list[NormalizedBusiness] = []
        for place in raw_places:
            if len(normalized) >= limit:
                break

            rating = place.get("rating")
            reviews = place.get("user_ratings_total")
            if min_rating is not None and rating is not None and float(rating) < float(min_rating):
                continue
            if min_reviews is not None and reviews is not None and int(reviews) < int(min_reviews):
                continue

            details = self._get_place_details(place.get("place_id", ""))
            item = self._normalize_place(place=place, details=details)
            if item:
                normalized.append(item)
        return normalized

    def _text_search(self, query: str) -> list[dict]:
        params = urlencode({"query": query, "key": self.api_key})
        request = Request(
            f"{self.text_search_url}?{params}",
            headers={"Accept": "application/json"},
        )
        payload = self._request_json(request)
        return payload.get("results", [])

    def _get_place_details(self, place_id: str) -> dict:
        if not place_id:
            return {}
        params = urlencode(
            {
                "place_id": place_id,
                "fields": (
                    "name,formatted_phone_number,website,url,formatted_address,"
                    "address_components,rating,user_ratings_total"
                ),
                "key": self.api_key,
            }
        )
        request = Request(
            f"{self.details_url}?{params}",
            headers={"Accept": "application/json"},
        )
        payload = self._request_json(request)
        return payload.get("result", {})

    def _request_json(self, request: Request) -> dict:
        try:
            with urlopen(request, timeout=15) as response:
                body = response.read().decode("utf-8")
                payload = json.loads(body)
                if payload.get("status") not in {"OK", "ZERO_RESULTS", None}:
                    logger.warning("Google Places API status=%s", payload.get("status"))
                return payload
        except Exception as exc:  # pragma: no cover
            logger.warning("Google Places request failed: %s", exc)
            return {}

    def _normalize_place(self, place: dict, details: dict) -> NormalizedBusiness | None:
        name = details.get("name") or place.get("name")
        if not name:
            return None

        address_components = details.get("address_components", [])
        mapped = _map_address_components(address_components)

        types = place.get("types", [])
        category = types[0].replace("_", " ").title() if types else ""
        rating = details.get("rating", place.get("rating"))
        review_count = details.get("user_ratings_total", place.get("user_ratings_total"))

        return NormalizedBusiness(
            name=name,
            category=category,
            website=details.get("website") or "",
            phone=details.get("formatted_phone_number") or "",
            address=mapped["address"] or place.get("formatted_address", ""),
            city=mapped["city"],
            state=mapped["state"],
            country=mapped["country"],
            postal_code=mapped["postal_code"],
            rating=float(rating) if rating is not None else None,
            review_count=int(review_count) if review_count is not None else None,
            source=self.source_name,
            source_url=details.get("url") or "",
            source_id=place.get("place_id", ""),
            metadata_json={
                "place_types": types,
                "google_business_status": place.get("business_status"),
            },
        )


def _map_address_components(components: list[dict]) -> dict[str, str]:
    mapped = {
        "street_number": "",
        "route": "",
        "city": "",
        "state": "",
        "country": "",
        "postal_code": "",
    }
    for component in components:
        types = component.get("types", [])
        value = component.get("long_name", "")
        if "street_number" in types:
            mapped["street_number"] = value
        elif "route" in types:
            mapped["route"] = value
        elif "locality" in types:
            mapped["city"] = value
        elif "administrative_area_level_1" in types:
            mapped["state"] = value
        elif "country" in types:
            mapped["country"] = value
        elif "postal_code" in types:
            mapped["postal_code"] = value

    mapped["address"] = " ".join(
        [piece for piece in [mapped["street_number"], mapped["route"]] if piece]
    ).strip()
    return mapped
