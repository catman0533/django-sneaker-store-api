from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services import BasketService
from .serializers import (
    BasketItemSerializer,
    BasketAddSerializer,
    BasketDeleteSerializer
)
from django.shortcuts import render

class BasketView(APIView):

    def get(self, request):
        """
        Получить текущее содержимое корзины.
        Используется при загрузке страницы или обновлении корзины.
        """
        items = BasketService.get_basket(request.user, request.session)
        serializer = BasketItemSerializer(items, many=True)
        return Response(serializer.data)

    def post(self, request):
        """
        Добавить товар в корзину.
        После добавления возвращает ВЕСЬ обновленный список товаров.
        """
        # 1. Валидация входящих данных
        serializer = BasketAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        product_id = serializer.validated_data['product_id']
        quantity = serializer.validated_data['quantity']

        # 2. Вызов сервиса для добавления товара
        BasketService.add_item(request.user, request.session, product_id, quantity)

        # 3. КЛЮЧЕВОЙ МОМЕНТ:
        # Вместо возврата 'res' (одного товара), мы заново получаем ВСЮ корзину.
        # Это заставит фронтенд обновить все цифры на экране.
        updated_items = BasketService.get_basket(request.user, request.session)

        # 4. Сериализуем весь обновленный список
        serializer = BasketItemSerializer(updated_items, many=True)

        # 5. Возвращаем обновленный список товаров целиком
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request):
        """
        Удалить товар из корзины.
        После удаления возвращает ВЕСЬ обновленный список товаров.
        """
        serializer = BasketDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        #product_id = serializer.validated_data['id']
        product_id = request.data.get('id')

        # Получаем количество, которое нужно вычесть (если фронтенд его передает)
        count = request.data.get('count')

        # 1. Удаление товара (ИСПРАВЛЕНО: добавлено BasketService.)
        BasketService.remove_item(request.user, request.session, product_id, count)

        # 2. КЛЮЧЕВОЙ МОМЕНТ:
        # Чтобы иконка корзины и список на экране уменьшились,
        # фронтенд должен получить новый список.
        updated_items = BasketService.get_basket(request.user, request.session)

        # Обратите внимание: имя сериализатора может отличаться в вашем коде
        # (BasketSerializer или BasketItemSerializer). Используйте тот, что был у вас на строке 66.
        serializer = BasketItemSerializer(updated_items, many=True)

        # Возвращаем 200 OK и обновленный список
        return Response(serializer.data, status=status.HTTP_200_OK)


# Обычный Django View для рендеринга страницы корзины (HTML)
def cart_page_view(request):
    # Берем данные корзины через сервис
    # ВАЖНО: убедитесь, что в BasketService.get_basket передается (request.user, request.session)
    # или исправьте вызов ниже в зависимости от реализации вашего сервиса.
    basket_items = BasketService.get_basket(request.user, request.session)

    return render(request, 'cart.html', {'items': basket_items})
