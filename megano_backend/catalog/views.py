from django.utils import timezone
# from rest_framework.filters import OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.filters import OrderingFilter
from rest_framework.pagination import PageNumberPagination

from .filters import ProductFilter  # Ваш новый фильтр
from .models import Category, Product, Sale, Banner
from .pagination import CatalogPagination
from .serializers import (
    CategorySerializer, ProductSerializer,
    SaleSerializer, BannerSerializer
)


# Пагинация для каталога
# class StandardResultsSetPagination(PageNumberPagination):
#    page_size = 10
#    page_size_query_param = 'limit'
#    max_page_size = 100

# GET /categories
class CategoryListView(generics.ListAPIView):
    """Возвращает список категорий (обычно только родительские)"""
    queryset = Category.objects.filter(parent__isnull=True)
    serializer_class = CategorySerializer


# GET /catalog
class CatalogListView(generics.ListAPIView):
    """Основной каталог с пагинацией, фильтрацией и сортировкой"""
    # Достаем товары вместе с картинками за 2 SQL-запроса вместо десятков
    queryset = Product.objects.prefetch_related('images', 'tags').all()
    serializer_class = ProductSerializer
    pagination_class = CatalogPagination  # Ваша новая пагинация
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ProductFilter  # Подключаем кастомный фильтр
    ordering_fields = ['price', 'rating', 'date', 'reviews']


# GET /products/popular
class PopularProductsView(generics.ListAPIView):
    """Популярные товары (сортировка по высокому рейтингу)"""
    serializer_class = ProductSerializer

    def get_queryset(self):
        # Берем топ-8 товаров
        return Product.objects.order_by('-rating')[:8]


# GET /products/limited
class LimitedProductsView(generics.ListAPIView):
    """Лимитированные товары (например, остаток меньше 10)"""
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(count__lt=10, count__gt=0)[:8]


# GET /sales
class SalesListView(generics.ListAPIView):
    """Список актуальных скидок"""
    serializer_class = SaleSerializer

    def get_queryset(self):
        now = timezone.now().date()
        # Фильтруем скидки, которые действуют сегодня
        return Sale.objects.filter(date_from__lte=now, date_to__gte=now)


# GET /banners
class BannerListView(generics.ListAPIView):
    """Список активных баннеров"""
    queryset = Banner.objects.filter(is_active=True)
    serializer_class = BannerSerializer


# GET /products/<int:pk>/
class ProductDetailView(generics.RetrieveAPIView):
    """Возвращает детальную информацию об одном конкретном товаре"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer


from rest_framework import viewsets, permissions
from .models import Review
from .serializers import ReviewSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

    # Разрешаем всем смотреть отзывы, но только авторизованным — создавать/редактировать
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    # def perform_create(self, serializer):
    # Когда создается отзыв, автоматически привязываем текущего юзера
    # serializer.save(user=self.request.user)

    def perform_create(self, serializer):
        # 1. Вытаскиваем id продукта из параметров URL (из <int:product_id>)
        product_id = self.kwargs.get('product_id')

        # 2. Сохраняем, передавая и пользователя, и id продукта
        serializer.save(
            user=self.request.user,
            product_id=product_id
        )
