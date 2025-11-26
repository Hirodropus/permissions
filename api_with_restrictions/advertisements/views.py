from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle

from advertisements.models import Advertisement
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter
from advertisements.permissions import IsAdminOrOwner, CanCreateAdvertisement

class AdvertisementViewSetThrottle(UserRateThrottle):
    rate = '20/minute'

class AdvertisementViewSetAnonThrottle(AnonRateThrottle):
    rate = '10/minute'

class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdvertisementFilter
    throttle_classes = [AdvertisementViewSetThrottle, AdvertisementViewSetAnonThrottle]

    def get_permissions(self):
        """Получение прав для действий."""
        if self.action == "create":
            return [IsAuthenticated(), CanCreateAdvertisement()]
        elif self.action in ["update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsAdminOrOwner()]
        return [AllowAny()]

    def get_queryset(self):
        """Возвращает queryset в зависимости от статуса пользователя."""
        queryset = super().get_queryset()

        # Для неавторизованных пользователей показываем только OPEN объявления
        if not self.request.user.is_authenticated:
            return queryset.filter(status='OPEN')

        return queryset

    def perform_destroy(self, instance):
        """Проверяем права перед удалением."""
        if not (instance.creator == self.request.user or self.request.user.is_staff):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Вы не можете удалить это объявление")
        super().perform_destroy(instance)