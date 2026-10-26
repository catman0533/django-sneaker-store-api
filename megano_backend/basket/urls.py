from django.urls import path

from .views import BasketView  # cart_page_view  # Убрали BasketRemoveView

urlpatterns = [
    # Один путь обрабатывает GET, POST и DELETE
    path('basket', BasketView.as_view(), name='basket'),

    # 2. Путь для визуальной страницы корзины (то, что видит человек)
    # path('cart/', cart_page_view, name='cart_page'),

]
