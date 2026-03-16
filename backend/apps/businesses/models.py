from django.db import models

from apps.search.models import SearchRun


class SearchResult(models.Model):
    """Normalized business record captured for a search run."""

    search_run = models.ForeignKey(
        SearchRun,
        on_delete=models.CASCADE,
        related_name="results",
    )
    source = models.CharField(max_length=100)
    source_id = models.CharField(max_length=255, blank=True)
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=255, blank=True)
    website = models.URLField(max_length=500, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    review_count = models.IntegerField(null=True, blank=True)
    source_url = models.URLField(max_length=500, blank=True)
    metadata_json = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["name", "phone"]),
            models.Index(fields=["name", "address"]),
            models.Index(fields=["website"]),
        ]

    def __str__(self) -> str:
        return f"SearchResult(id={self.id}, name={self.name})"
