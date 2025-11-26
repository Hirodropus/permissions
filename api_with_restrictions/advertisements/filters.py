from django_filters import rest_framework as filters
from django_filters import DateFromToRangeFilter

from advertisements.models import Advertisement


class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений."""

    created_at = DateFromToRangeFilter()
    status = filters.CharFilter()
    creator = filters.NumberFilter()  # Добавляем фильтр по создателю

    class Meta:
        model = Advertisement
        fields = ['created_at', 'status', 'creator']