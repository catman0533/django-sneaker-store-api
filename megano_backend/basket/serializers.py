from rest_framework import serializers
from .models import BasketItem


class BasketItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.id', read_only=True)
    title = serializers.CharField(source='product.title', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = BasketItem
        fields = ('product_id', 'title', 'price', 'quantity')


class BasketListSerializer(serializers.Serializer):
    items = BasketItemSerializer(many=True)
    total = serializers.SerializerMethodField()

    def get_total(self, obj):
        return sum(item.product.price * item.quantity for item in obj['items'])


class BasketAddSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class BasketDeleteSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()