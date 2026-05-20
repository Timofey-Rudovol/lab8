from django.urls import path

from .views import (
    ReadingCreateView,
    ReadingDeleteView,
    ReadingDetailView,
    ReadingListView,
    ReadingUpdateView,
)

urlpatterns = [
    path('', ReadingListView.as_view(), name='reading_list'),
    path('create/', ReadingCreateView.as_view(), name='reading_create'),
    path('<int:pk>/', ReadingDetailView.as_view(), name='reading_detail'),
    path('<int:pk>/edit/', ReadingUpdateView.as_view(), name='reading_update'),
    path('<int:pk>/delete/', ReadingDeleteView.as_view(), name='reading_delete'),
]
