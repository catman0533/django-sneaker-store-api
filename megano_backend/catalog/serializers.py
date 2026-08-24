from rest_framework import serializers
from .models import Category, Product, Sale, Banner, Tag, ProductImage

class SubCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'icon']

class CategorySerializer(serializers.ModelSerializer):
    # Предполагается, что в модели Category есть related_name='subcategories' для поля parent
    subcategories = SubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'icon', 'subcategories']

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']

class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.ImageField(source='image', use_url=True)

    class Meta:
        model = ProductImage
        fields = ['src']


class ProductSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    # Меняем название под требования фронтенда
    freeDelivery = serializers.BooleanField(source='free_delivery', read_only=True)

    # Если в модели есть related_name для отзывов или метод, раскомментируйте:
    # reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title',
            'description', 'freeDelivery', 'images', 'tags', 'rating'
            # 'reviews', # Добавьте сюда, если нужны отзывы
        ]

class SaleSerializer(serializers.ModelSerializer):
    # Данные товара, на который действует скидка
    price = serializers.DecimalField(max_digits=10, decimal_places=2, source='product.price')
    title = serializers.CharField(source='product.title')
    images = ProductImageSerializer(many=True, read_only=True, source='product.images')

    class Meta:
        model = Sale
        fields = ['id', 'price', 'sale_price', 'date_from', 'date_to', 'title', 'images']

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ['id', 'title', 'description', 'link', 'image']