
from django.urls import path
from .views import CategoryListView, ProductListView

urlpatterns = [
    path('categories', CategoryListView.as_view()),
    path('catalog', ProductListView.as_view()),
    path('products/popular', ProductListView.as_view(), {'label': 'popular'}),
    path('products/limited', ProductListView.as_view(), {'label': 'limited'}),
    path('sales', ProductListView.as_view(), {'label': 'sale'}),
    path('banners', ProductListView.as_view(), {'label': 'banner'}),
]
