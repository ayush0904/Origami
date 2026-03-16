from django.urls import path

from apps.search.views import SearchCreateAPIView, SearchDetailAPIView, SearchExportAPIView

urlpatterns = [
    path("search", SearchCreateAPIView.as_view(), name="search-create"),
    path("search/<int:pk>", SearchDetailAPIView.as_view(), name="search-detail"),
    path("search/<int:pk>/export", SearchExportAPIView.as_view(), name="search-export"),
]
