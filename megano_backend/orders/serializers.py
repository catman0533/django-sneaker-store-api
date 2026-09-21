from rest_framework import serializers
from .models import Order, OrderProduct
from catalog.serializers import ProductSerializer

class OrderProductSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(source='product.id')
    title = serializers.CharField(source='product.title')
    price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2)
    description = serializers.CharField(source='product.description')
    images = serializers.SerializerMethodField()

    class Meta:
        model = OrderProduct
        fields = ['id', 'title', 'price', 'count', 'description', 'images']

    def get_images(self, obj):
        return [{"src": img.image.url, "alt": "image"} for img in obj.product.images.all()]

class OrderSerializer(serializers.ModelSerializer):
    # CamelCase поля для фронтенда
    fullName = serializers.CharField(source='full_name', required=False)
    deliveryType = serializers.CharField(source='delivery_type', required=False)
    paymentType = serializers.CharField(source='payment_type', required=False)
    createdAt = serializers.DateTimeField(source='created_at', format="%Y-%m-%d %H:%M", read_only=True)
    totalCost = serializers.SerializerMethodField()

    # Подключаем сериализатор товаров (укажите правильное related_name вместо orderproduct_set, если меняли его в моделях)
    products = OrderProductSerializer(source='orderproduct_set', many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 'createdAt', 'fullName', 'email', 'phone',
            'deliveryType', 'paymentType', 'totalCost', 'status',
            'city', 'address', 'products'
        )

    def get_totalCost(self, obj):
        # Подсчет итоговой суммы заказа
        # Если related_name в OrderProduct другой, замените orderproduct_set
        return sum(item.product.price * item.count for item in obj.orderproduct_set.all())
