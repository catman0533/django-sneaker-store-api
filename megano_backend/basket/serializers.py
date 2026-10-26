from rest_framework import serializers

# 2. Импортируем модели товара из приложения catalog (как ты и сказал)
from catalog.models import ProductImage, Tag, Review
# 1. Импортируем модель корзины из текущего приложения (basket)
from .models import BasketItem


# --- СЕРИАЛИЗАТОРЫ ДЛЯ ВЛОЖЕННЫХ ОБЪЕКТОВ ---

class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.ImageField(source='image', use_url=True)
    alt = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['src', 'alt']

    def get_alt(self, obj):
        return "Image alt string"


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['id', 'rating']


# --- ОСНОВНОЙ СЕРИАЛИЗАТОР (ДЛЯ ОТВЕТА API) ---

class BasketItemSerializer(serializers.ModelSerializer):
    # добавляем эту строку
    id = serializers.ReadOnlyField(source='product.id')

    # Эти поля "вытягиваются" из связанной модели Product через .product
    category = serializers.ReadOnlyField(source='product.category.id')
    price = serializers.ReadOnlyField(source='product.price')
    date = serializers.ReadOnlyField(
        source='product.date')  # Проверь, точно ли в Product поле называется date? Если created_at, замени на product.created_at
    title = serializers.ReadOnlyField(source='product.title')
    description = serializers.ReadOnlyField(source='product.description')
    is_available = serializers.ReadOnlyField(source='product.is_available')

    # Вложенные списки
    images = ProductImageSerializer(source='product.images', many=True, read_only=True)
    tags = TagSerializer(source='product.tags', many=True, read_only=True)
    reviews = ReviewSerializer(source='product.reviews', many=True, read_only=True)

    # Переименовываем quantity (из модели BasketItem) в count (для фронтенда)
    count = serializers.ReadOnlyField(source='quantity')

    class Meta:
        model = BasketItem
        fields = [
            'id', 'category', 'price', 'count', 'date',
            'title', 'description', 'is_available',
            'images', 'tags', 'reviews'
        ]


# --- СЕРИАЛИЗАТОРЫ ДЛЯ ЗАПРОСОВ (ДЛЯ ДОБАВЛЕНИЯ/УДАЛЕНИЯ) ---

class BasketAddSerializer(serializers.Serializer):
    # Принимает id товара и маппит его в product_id модели корзины
    id = serializers.IntegerField(source='product_id')
    # Принимает count и маппит его в quantity
    count = serializers.IntegerField(source='quantity', min_value=1)


class BasketDeleteSerializer(serializers.Serializer):
    id = serializers.IntegerField(source='product.id')
