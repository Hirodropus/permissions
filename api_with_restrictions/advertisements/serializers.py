from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from advertisements.models import Advertisement

class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name',)

class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(
        read_only=True,
    )

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', 'updated_at')

    def create(self, validated_data):
        """Метод для создания"""
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def validate(self, data):
        """Метод для валидации. Вызывается при создании и обновлении."""
        request = self.context['request']
        user = request.user

        # Проверяем, что у пользователя не больше 10 открытых объявлений
        if request.method == 'POST':
            if user.is_authenticated:
                open_ads_count = Advertisement.objects.filter(
                    creator=user,
                    status='OPEN'
                ).count()
                if open_ads_count >= 10:
                    raise ValidationError(
                        'У вас не может быть больше 10 открытых объявлений'
                    )
        # При обновлении проверяем права, если пользователь не админ
        if request.method in ['PUT', 'PATCH'] and not user.is_staff:
            instance = self.instance
            if instance and instance.creator != user:
                raise ValidationError(
                    'Вы можете изменять только свои объявления'
                )

        return data

    def update(self, instance, validated_data):
        """Переопределяем update для дополнительных проверок."""
        user = self.context['request'].user

        # Админы могут обновлять любые объявления
        if user.is_staff:
            return super().update(instance, validated_data)

        # Обычные пользователи могут обновлять только свои объявления
        if instance.creator == user:
            return super().update(instance, validated_data)

        raise ValidationError('Вы можете изменять только свои объявления')