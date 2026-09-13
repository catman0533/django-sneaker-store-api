from django.urls import path
from .views import (
    CategoryListView,
    CatalogListView,
    PopularProductsView,
    LimitedProductsView,
    SalesListView,
    BannerListView,
    ProductDetailView,
    ReviewViewSet
)

urlpatterns = [
    path('categories/', CategoryListView.as_view()),
    path('catalog/', CatalogListView.as_view()),
    path('products/popular/', PopularProductsView.as_view()),
    path('products/limited/', LimitedProductsView.as_view()),
    path('sales/', SalesListView.as_view()),
    path('banners/', BannerListView.as_view()),

    # Детальная страница товара
    path('product/<int:pk>/', ProductDetailView.as_view()),

    # Отзывы к товару (добавлен слеш в конце reviews/)
    path('product/<int:product_id>/reviews', ReviewViewSet.as_view({
        'get': 'list',    # GET запрос вернет список отзывов
        'post': 'create'  # POST запрос создаст новый отзыв
    }), name='product-reviews'),
]
