from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from rest_framework import status
from django.shortcuts import get_object_or_404

from .models import Order, OrderProduct
from catalog.models import Product
from .serializers import OrderSerializer

class OrderListView(APIView):
    def get(self, request):
        # Оптимизация запросов к БД
        orders = Order.objects.prefetch_related('orderproduct_set')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        cart_items = request.data
        if not isinstance(cart_items, list):
            return Response({"detail": "Ожидался массив товаров."}, status=status.HTTP_400_BAD_REQUEST)

        order = Order.objects.create()

        for item in cart_items:
            product_id = item.get('id')
            count = item.get('count', 1)

            try:
                product = Product.objects.get(id=product_id)
                OrderProduct.objects.create(order=order, product=product, count=count)
            except Product.DoesNotExist:
                continue

        return Response({"orderId": order.id}, status=status.HTTP_200_OK)

class OrderDetailView(APIView):
    def get(self, request, id):
        order = get_object_or_404(Order, id=id)
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, id):
        order = get_object_or_404(Order, id=id)
        # Убрано partial=True, чтобы сериализатор требовал все обязательные поля
        serializer = OrderSerializer(order, data=request.data)

        #if serializer.is_valid():
        #    serializer.save()
        #    return Response(serializer.data, status=status.HTTP_200_OK)

        if serializer.is_valid():
            serializer.save()
            # Добавляем orderId в ответ
            return Response({"orderId": order.id}, status=status.HTTP_200_OK)


        # Получаем список проблемных/отсутствующих полей
        missing_fields = list(serializer.errors.keys())

        return Response(
            {"error": f"Отсутствуют или некорректны поля: {', '.join(missing_fields)}"},
            status=status.HTTP_400_BAD_REQUEST
        )

#from rest_framework.views import APIView
#from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Order

class Payment(APIView):
    def post(self, request, id):
        # 1. Получаем заказ из БД (это уберет красное подчеркивание)
        order = get_object_or_404(Order, id=id)

        # 2. Достаем номер карты из данных фронтенда
        number = request.data.get('number')

        # 3. Проверки данных
        if not number:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        # Заглушка: отказ, если номер заканчивается на 0
        if str(number).endswith('0'):
            return Response({"error": "Отказ платежной системы"}, status=status.HTTP_400_BAD_REQUEST)

        # 4. Обновляем статус заказа (поле status, а не paid)
        order.status = 'accepted'
        order.save()

        # 5. Возвращаем 200 OK
        return Response(status=status.HTTP_200_OK)
