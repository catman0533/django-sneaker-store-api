from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import BasketService

# Этот класс отвечает за GET (список) и POST (добавление)
class BasketView(APIView):

    def get(self, request):
        """Получить содержимое корзины"""
        data = BasketService.get_basket(request.user, request.session)
        return Response(data)

    def post(self, request):
        """Добавить товар в корзину"""
        product_id = request.data.get('product_id')
        quantity = request.data.get('quantity', 1)

        if not product_id:
            return Response({"error": "product_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        res = BasketService.add_item(request.user, request.session, product_id, quantity)
        return Response(res, status=status.HTTP_201_CREATED)


# Этот класс отвечает только за DELETE (удаление конкретного товара)
class BasketRemoveView(APIView):

    def delete(self, request, product_id):
        """Удалить товар из корзины по его ID"""
        res = BasketService.remove_item(request.user, request.session, product_id)
        return Response(res, status=status.HTTP_200_OK)
