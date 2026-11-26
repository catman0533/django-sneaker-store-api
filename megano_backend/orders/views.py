from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from basket.services import BasketService

from catalog.models import Product
from .models import Order, OrderProduct
from .serializers import OrderSerializer


class OrderListView(APIView):
    def get(self, request):
        orders = Order.objects.prefetch_related('orderproduct_set__product__images')
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        cart_items = request.data
        if not isinstance(cart_items, list):
            return Response({"detail": "Ожидался массив товаров."}, status=status.HTTP_400_BAD_REQUEST)

        # Получаем только существующие ID товаров одним запросом (замена try-except)
        requested_ids = [item.get('id') for item in cart_items if item.get('id')]
        valid_product_ids = set(Product.objects.filter(id__in=requested_ids).values_list('id', flat=True))

        order = Order.objects.create()

        # Формируем список для bulk_create, пропуская несуществующие товары
        order_products = [
            OrderProduct(order=order, product_id=item['id'], count=item.get('count', 1))
            for item in cart_items if item.get('id') in valid_product_ids
        ]

        OrderProduct.objects.bulk_create(order_products)

        return Response({"orderId": order.id}, status=status.HTTP_200_OK)


class OrderDetailView(APIView):
    def get(self, request, id):
        queryset = Order.objects.prefetch_related('orderproduct_set__product__images')
        order = get_object_or_404(queryset, id=id)
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, id):
        queryset = Order.objects.prefetch_related('orderproduct_set__product__images')
        order = get_object_or_404(queryset, id=id)

        serializer = OrderSerializer(order, data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response({"orderId": order.id}, status=status.HTTP_200_OK)

        missing_fields = list(serializer.errors.keys())
        return Response(
            {"error": f"Отсутствуют или некорректны поля: {', '.join(missing_fields)}"},
            status=status.HTTP_400_BAD_REQUEST
        )


class Payment(APIView):
    def post(self, request, id):
        order = get_object_or_404(Order, id=id)
        number = request.data.get('number')

        if not number:
            return Response(status=status.HTTP_400_BAD_REQUEST)

        if str(number).endswith('0'):
            return Response({"error": "Отказ платежной системы"}, status=status.HTTP_400_BAD_REQUEST)

        order.status = 'accepted'
        order.save()

        # Очищаем корзину после успешной оплаты
        BasketService.clear_basket(request.user, request.session)

        return Response(status=status.HTTP_200_OK)
