"""Simple business deduplication helpers."""

from __future__ import annotations

from urllib.parse import urlparse

from apps.businesses.schemas import NormalizedBusiness


def dedupe_businesses(businesses: list[NormalizedBusiness]) -> list[NormalizedBusiness]:
    """Remove duplicates by name+phone, name+address, or website domain."""
    unique_items: list[NormalizedBusiness] = []
    seen_name_phone: set[tuple[str, str]] = set()
    seen_name_address: set[tuple[str, str]] = set()
    seen_domains: set[str] = set()

    for business in businesses:
        name = _norm(business.name)
        phone = _norm(business.phone)
        address = _norm(business.address)
        domain = _domain(business.website)

        name_phone_key = (name, phone)
        name_address_key = (name, address)

        if phone and name_phone_key in seen_name_phone:
            continue
        if address and name_address_key in seen_name_address:
            continue
        if domain and domain in seen_domains:
            continue

        if phone:
            seen_name_phone.add(name_phone_key)
        if address:
            seen_name_address.add(name_address_key)
        if domain:
            seen_domains.add(domain)

        unique_items.append(business)

    return unique_items


def _norm(value: str | None) -> str:
    return (value or "").strip().lower()


def _domain(website: str | None) -> str:
    if not website:
        return ""
    parsed = urlparse(website if "://" in website else f"https://{website}")
    return parsed.netloc.lower().replace("www.", "")
