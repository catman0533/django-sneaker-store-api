from django.urls import path
from .views import (
    CategoryListView,
    CatalogListView,
    PopularProductsView,
    LimitedProductsView,
    SalesListView,
    BannerListView
)

urlpatterns = [
    path('categories/', CategoryListView.as_view()),
    path('catalog/', CatalogListView.as_view()),
    path('products/popular/', PopularProductsView.as_view()),
    path('products/limited/', LimitedProductsView.as_view()),
    path('sales/', SalesListView.as_view()),
    path('banners/', BannerListView.as_view()),
]