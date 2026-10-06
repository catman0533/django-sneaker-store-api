from rest_framework import serializers

from .models import Category, Product, Sale, Banner, Tag, ProductImage, Review


# --- 1. Сначала мелкие сериализаторы ---

class SubCategorySerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='name')
    image = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'title', 'image']

    def get_image(self, obj):
        if obj.icon:
            return {"src": obj.icon.url, "alt": "Image alt string"}
        return None


class CategorySerializer(serializers.ModelSerializer):
    title = serializers.CharField(source='name')
    image = serializers.SerializerMethodField()
    subcategories = SubCategorySerializer(many=True, read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'title', 'image', 'subcategories']

    def get_image(self, obj):
        if obj.icon:
            return {"src": obj.icon.url, "alt": "Image alt string"}
        return None


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name']


class ProductImageSerializer(serializers.ModelSerializer):
    src = serializers.ImageField(source='image', use_url=True)
    alt = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['src', 'alt']

    def get_alt(self, obj):
        return "Image alt string"


# --- 2. СЕРЕАЛИЗАТОР ОТЗЫВА (Должен быть выше ProductSerializer) ---

class ReviewSerializer(serializers.ModelSerializer):
    # Извлекаем данные из связанной модели User
    author = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    # Переименовываем поле rating в rate и created_at в date для соответствия вашему ТЗ
    rate = serializers.IntegerField(source='rating')
    date = serializers.DateTimeField(source='created_at', read_only=True)

    class Meta:
        model = Review
        # Теперь поля точно соответствуют вашему запросу
        fields = ['author', 'email', 'text', 'rate', 'date']


# --- 3. СЕРЕАЛИЗАТОР ПРОДУКТА ---

class ProductSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    # Вместо SerializerMethodField используем ReviewSerializer напрямую.
    # Благодаря related_name='reviews' в модели Review, DRF сам поймет, как найти отзывы.
    reviews = ReviewSerializer(many=True, read_only=True)
    # Указываем DRF брать данные из f_d, но отдавать как fullDescription
    fullDescription = serializers.CharField(source='full_description', read_only=True)
    freeDelivery = serializers.BooleanField(source='free_delivery', read_only=True)
    price = serializers.FloatField()
    rating = serializers.FloatField()

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'price', 'count', 'date', 'title',
            'description', 'fullDescription', 'freeDelivery', 'images', 'tags', 'rating', 'reviews'
        ]

    # МЕТОД get_reviews УДАЛЕН, так как он больше не нужен и только мешал.


# --- 4. Остальные сериализаторы ---

class SaleSerializer(serializers.ModelSerializer):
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
