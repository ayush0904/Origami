"""CSV export utility for search results."""

from __future__ import annotations

import csv
from io import StringIO

from apps.search.models import SearchRun


def export_search_results_csv(search_run: SearchRun) -> str:
    """Build CSV output for a search run with readable headers."""
    headers = [
        "Name",
        "Category",
        "Website",
        "Phone",
        "Address",
        "City",
        "State",
        "Rating",
        "Review Count",
        "Source",
        "Source URL",
    ]

    buffer = StringIO()
    writer = csv.writer(buffer, quoting=csv.QUOTE_MINIMAL)
    writer.writerow(headers)
    for result in search_run.results.all():
        writer.writerow(
            [
                result.name,
                result.category,
                result.website,
                result.phone,
                result.address,
                result.city,
                result.state,
                result.rating,
                result.review_count,
                result.source,
                result.source_url,
            ]
        )
    return buffer.getvalue()
