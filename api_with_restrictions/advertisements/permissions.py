from rest_framework import permissions
from advertisements.models import Advertisement

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение на изменение/удаление только для владельца объявления.
    """
    def has_object_permission(self, request, view, obj):
        # Чтение разрешено для всех запросов
        if request.method in permissions.SAFE_METHODS:
            return True

        # Запись разрешена только владельцу
        return obj.creator == request.user

class IsOwner(permissions.BasePermission):
    """
    Разрешение только для владельца объявления.
    """
    def has_object_permission(self, request, view, obj):
        return obj.creator == request.user

class CanCreateAdvertisement(permissions.BasePermission):
    """
    Проверка, что у пользователя не больше 10 открытых объявлений.
    """
    def has_permission(self, request, view):
        if request.method == 'POST':
            open_ads_count = Advertisement.objects.filter(
                creator=request.user,
                status='OPEN'
            ).count()
            return open_ads_count < 10
        return True

class IsAdminOrOwner(permissions.BasePermission):
    """
    Разрешение для админов или владельцев.
    Админы могут выполнять любые действия, обычные пользователи - только со своими объявлениями.
    """
    def has_object_permission(self, request, view, obj):
        # Админы могут всё
        if request.user and request.user.is_staff:
            return True

        # Владельцы могут редактировать/удалять свои объявления
        return obj.creator == request.user


class IsAdminUser(permissions.BasePermission):
    """
    Разрешение только для админов.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_staff

    def has_object_permission(self, request, view, obj):
        return request.user and request.user.is_staff