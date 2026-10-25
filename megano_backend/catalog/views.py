from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, viewsets, permissions
from rest_framework.filters import OrderingFilter

from .filters import ProductFilter
from .models import Category, Product, Sale, Banner, Review
from .pagination import CatalogPagination
from .serializers import (
    CategorySerializer, ProductSerializer,
    SaleSerializer, BannerSerializer, ReviewSerializer
)

# GET /categories
class CategoryListView(generics.ListAPIView):
    """Возвращает список категорий (обычно только родительские)"""
    # Добавлен prefetch_related для подкатегорий (связь Один ко Многим)
    queryset = Category.objects.filter(parent__isnull=True).prefetch_related('subcategories')
    serializer_class = CategorySerializer


# GET /catalog
class CatalogListView(generics.ListAPIView):
    """Основной каталог с пагинацией, фильтрацией и сортировкой"""
    # Добавлен reviews__user для отзывов и их авторов
    queryset = Product.objects.prefetch_related('images', 'tags', 'reviews__user').all()
    serializer_class = ProductSerializer
    pagination_class = CatalogPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_class = ProductFilter
    ordering_fields = ['price', 'rating', 'date', 'reviews']


# GET /products/popular
class PopularProductsView(generics.ListAPIView):
    """Популярные товары (сортировка по высокому рейтингу)"""
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.prefetch_related(
            'images', 'tags', 'reviews__user'
        ).order_by('-rating')[:8]


# GET /products/limited
class LimitedProductsView(generics.ListAPIView):
    """Лимитированные товары (например, остаток меньше 10)"""
    serializer_class = ProductSerializer

    def get_queryset(self):
        return Product.objects.prefetch_related(
            'images', 'tags', 'reviews__user'
        ).filter(count__lt=10, count__gt=0)[:8]


# GET /sales
class SalesListView(generics.ListAPIView):
    """Список актуальных скидок"""
    serializer_class = SaleSerializer

    def get_queryset(self):
        now = timezone.now().date()
        # select_related для продукта (ForeignKey), prefetch_related для его картинок
        return Sale.objects.select_related('product').prefetch_related(
            'product__images'
        ).filter(date_from__lte=now, date_to__gte=now)


# GET /banners
class BannerListView(generics.ListAPIView):
    """Список активных баннеров"""
    # Оптимизация не требуется, нет вложенных связей
    queryset = Banner.objects.filter(is_active=True)
    serializer_class = BannerSerializer


# GET /products/<int:pk>/
class ProductDetailView(generics.RetrieveAPIView):
    """Возвращает детальную информацию об одном конкретном товаре"""
    queryset = Product.objects.prefetch_related('images', 'tags', 'reviews__user').all()
    serializer_class = ProductSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    # select_related для получения данных автора отзыва (ForeignKey)
    queryset = Review.objects.select_related('user').all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        product_id = self.kwargs.get('product_id')
        serializer.save(
            user=self.request.user,
            product_id=product_id
        )
