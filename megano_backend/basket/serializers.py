from rest_framework import serializers
from .models import BasketItem

class BasketItemSerializer(serializers.ModelSerializer):
    product_name = serializers.ReadOnlyField(source='product.name')
    product_price = serializers.ReadOnlyField(source='product.price')

    class Meta:
        model = BasketItem
        fields = ['id', 'product', 'product_name', 'product_price', 'quantity']

class BasketAddSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)

class BasketDeleteSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()