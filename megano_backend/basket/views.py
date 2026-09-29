from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render

from .services import BasketService
from .serializers import (
    BasketItemSerializer,
    BasketAddSerializer,
    BasketDeleteSerializer
)

class BasketView(APIView):
    # Вспомогательный метод, чтобы не дублировать код возврата корзины 3 раза
    def _get_basket_response(self, request, status_code=status.HTTP_200_OK):
        items = BasketService.get_basket(request.user, request.session)
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data, status=status_code)

    def get(self, request):
        return self._get_basket_response(request)

    def post(self, request):
        serializer = BasketAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        BasketService.add_item(
            request.user,
            request.session,
            serializer.validated_data['product_id'],
            serializer.validated_data['quantity']
        )
        return self._get_basket_response(request, status.HTTP_201_CREATED)

    def delete(self, request):
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Оставляем как было у вас:
        BasketService.remove_item(
            request.user,
            request.session,
            request.data.get('id'),
            request.data.get('count')
        )
        return self._get_basket_response(request)




