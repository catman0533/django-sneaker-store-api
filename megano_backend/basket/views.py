
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .models import Basket, BasketItem
from .serializers import BasketItemSerializer, BasketAddSerializer, BasketDeleteSerializer

class BasketView(APIView):
    permission_classes = [AllowAny]

    def _get_basket(self, request):
        if request.user.is_authenticated:
            basket, _ = Basket.objects.get_or_create(user=request.user)
        else:
            if not request.session.session_key:
                request.session.create()
            basket, _ = Basket.objects.get_or_create(session_key=request.session.session_key)
        return basket

    def get(self, request):
        basket = self._get_basket(request)
        items = basket.items.select_related('product').all()
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = BasketAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        basket = self._get_basket(request)
        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        item, created = BasketItem.objects.get_or_create(
            basket=basket,
            product_id=product_id,
            defaults={'quantity': quantity}
        )

        if not created:
            item.quantity += quantity
            item.save()

        return Response({'detail': 'Товар добавлен'}, status=status.HTTP_200_OK)

    def delete(self, request):
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        basket = self._get_basket(request)
        product_id = serializer.validated_data['product_id']
        item = basket.items.filter(product_id=product_id).first()
        if not item:
            return Response({'detail': 'Товар не найден'}, status=status.HTTP_404_NOT_FOUND)

        item.delete()
        return Response({'detail': 'Товар удален'}, status=status.HTTP_200)