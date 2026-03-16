from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from unittest.mock import Mock, patch

from apps.businesses.schemas import NormalizedBusiness
from apps.search.models import SearchRun


class SearchApiFlowTests(APITestCase):
    @patch("apps.search.services.search_pipeline._build_adapter")
    def test_search_create_detail_and_export(self, mock_build_adapter) -> None:
        mock_adapter = Mock()
        mock_adapter.search_businesses.return_value = [
            NormalizedBusiness(
                name="The Chicago Dental Studio",
                category="Dentist",
                website="https://thechicagodentalstudio.com",
                phone="+1-312-555-9090",
                address="707 N Wells St",
                city="Chicago",
                state="IL",
                country="USA",
                postal_code="60654",
                rating=4.8,
                review_count=320,
                source="test-source",
                source_url="https://maps.example.org/place/1",
                source_id="test-1",
                metadata_json={},
            )
        ]
        mock_build_adapter.return_value = mock_adapter

        create_response = self.client.post(
            reverse("search-create"),
            data={"prompt": "Find dentists in Chicago with 4.5+ rating and at least 20 reviews"},
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertIn("id", create_response.data)
        self.assertGreaterEqual(len(create_response.data["results"]), 1)

        search_id = create_response.data["id"]
        detail_response = self.client.get(reverse("search-detail", kwargs={"pk": search_id}))
        self.assertEqual(detail_response.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_response.data["id"], search_id)
        self.assertEqual(detail_response.data["status"], "completed")

        export_response = self.client.get(reverse("search-export", kwargs={"pk": search_id}))
        self.assertEqual(export_response.status_code, status.HTTP_200_OK)
        self.assertEqual(export_response["Content-Type"], "text/csv")
        self.assertIn("Name,Category,Website", export_response.content.decode("utf-8"))

        self.assertEqual(SearchRun.objects.count(), 1)
