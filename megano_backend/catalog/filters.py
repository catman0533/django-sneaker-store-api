import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):
    # Если фронт шлет filter[name], это нужно обрабатывать отдельно,
    # но обычно они шлют просто name=... или параметры внутри объекта filter
    name = django_filters.CharFilter(field_name='title', lookup_expr='icontains')
    minPrice = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    maxPrice = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    freeDelivery = django_filters.BooleanFilter(field_name='free_delivery')
    available = django_filters.BooleanFilter(method='filter_available')
    category = django_filters.NumberFilter()

    class Meta:
        model = Product
        fields = ['category']

    def filter_available(self, queryset, name, value):
        if value:
            return queryset.filter(count__gt=0)
        return queryset
