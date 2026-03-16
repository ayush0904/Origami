from django.db import models


class SearchRunStatus(models.TextChoices):
    """Lifecycle states for a search execution."""

    PENDING = "pending", "Pending"
    COMPLETED = "completed", "Completed"
    FAILED = "failed", "Failed"


class SearchRun(models.Model):
    """Stores the input and parsed representation of one search request."""

    raw_prompt = models.TextField()
    parsed_query_json = models.JSONField(default=dict)
    status = models.CharField(
        max_length=20,
        choices=SearchRunStatus.choices,
        default=SearchRunStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"SearchRun(id={self.id}, status={self.status})"
