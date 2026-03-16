from __future__ import annotations

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.exports.services.csv_exporter import export_search_results_csv
from apps.search.models import SearchRun
from apps.search.serializers import SearchRequestSerializer, SearchRunSerializer
from apps.search.services.search_pipeline import run_search_pipeline


class SearchCreateAPIView(APIView):
    """Create a new search run from natural language prompt."""

    def post(self, request, *args, **kwargs):
        serializer = SearchRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        search_run = run_search_pipeline(serializer.validated_data["prompt"])
        payload = SearchRunSerializer(search_run).data
        return Response(payload, status=status.HTTP_201_CREATED)


class SearchDetailAPIView(APIView):
    """Return one search run with all results."""

    def get(self, request, pk: int, *args, **kwargs):
        search_run = get_object_or_404(SearchRun.objects.prefetch_related("results"), pk=pk)
        return Response(SearchRunSerializer(search_run).data, status=status.HTTP_200_OK)


class SearchExportAPIView(APIView):
    """Export search results as CSV."""

    def get(self, request, pk: int, *args, **kwargs):
        search_run = get_object_or_404(SearchRun.objects.prefetch_related("results"), pk=pk)
        csv_content = export_search_results_csv(search_run)

        response = HttpResponse(csv_content, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="search_{search_run.id}.csv"'
        return response
