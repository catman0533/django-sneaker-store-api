from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from catalog.models import Product
from .models import BasketItem
from .serializers import (
    BasketAddSerializer,
    BasketDeleteSerializer,
    BasketListSerializer,
)


class BasketView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        items = BasketItem.objects.filter(user=request.user).select_related('product')
        serializer = BasketListSerializer({'items': items})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = BasketAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product = get_object_or_404(Product, id=serializer.validated_data['product_id'])
        quantity = serializer.validated_data['quantity']

        item, created = BasketItem.objects.get_or_create(
            user=request.user,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            item.quantity += quantity
            item.save()

        return Response({'detail': 'Товар добавлен в корзину'}, status=status.HTTP_200_OK)

    def delete(self, request):
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        item = BasketItem.objects.filter(
            user=request.user,
            product_id=serializer.validated_data['product_id']
        ).first()

        if item is None:
            return Response({'detail': 'Товар не найден в корзине'}, status=status.HTTP_404_NOT_FOUND)

        item.delete()
        return Response({'detail': 'Товар удалён из корзины'}, status=status.HTTP_200_OK)
