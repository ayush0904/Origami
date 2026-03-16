"""API serializers for search endpoints."""

from __future__ import annotations

from rest_framework import serializers

from apps.businesses.models import SearchResult
from apps.search.models import SearchRun


class SearchRequestSerializer(serializers.Serializer):
    prompt = serializers.CharField()


class SearchResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchResult
        fields = [
            "id",
            "source",
            "source_id",
            "name",
            "category",
            "website",
            "phone",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "rating",
            "review_count",
            "source_url",
            "metadata_json",
            "created_at",
        ]


class SearchRunSerializer(serializers.ModelSerializer):
    results = SearchResultSerializer(many=True, read_only=True)

    class Meta:
        model = SearchRun
        fields = [
            "id",
            "raw_prompt",
            "parsed_query_json",
            "status",
            "created_at",
            "results",
        ]
