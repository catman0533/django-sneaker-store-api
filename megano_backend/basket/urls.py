from django.urls import path
from .views import BasketView, BasketRemoveView

urlpatterns = [
    # Путь для получения списка корзины и добавления товара
    path('basket/', BasketView.as_view(), name='basket'),

    # Путь для удаления конкретного товара из корзины
    # <int:product_id> означает, что ID товара будет передаваться прямо в URL
    path('basket/<int:product_id>/', BasketRemoveView.as_view(), name='basket-remove'),
]
