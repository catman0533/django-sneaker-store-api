from django.urls import path

from .views import OrderListView, OrderDetailView, Payment

urlpatterns = [
    # Список заказов и создание черновика
    path('orders', OrderListView.as_view(), name='order-list'),

    # Детали заказа, подтверждение и оплата
    path('order/<int:id>', OrderDetailView.as_view(), name='order-detail'),
    path('order/<int:id>/', OrderDetailView.as_view(), name='order-detail-slash'),

    # Оплата
    # path('payment', Payment.as_view(), name='payment'),
    # Оплата
    path('payment/<int:id>', Payment.as_view(), name='payment'),
    path('payment/<int:id>/', Payment.as_view(), name='payment-slash'),

]
