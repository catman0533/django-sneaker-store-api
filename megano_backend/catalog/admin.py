from django.contrib import admin
from .models import Product, Category, ProductImage, Tag, Review, Sale, Banner  # Импортируем всё сразу

# 1. Настройка Inline (чтобы картинки редактировались прямо в карточке товара)
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

# 2. Настройка админки для Product (Рекомендуемый способ)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = ('id', 'title', 'price', 'category', 'count', 'description', 'get_tags')
    # Подключаем картинки внутрь товара
    inlines = [ProductImageInline]

    # Оптимизация запросов к БД для ManyToMany поля
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('tags')

    @admin.display(description='Теги')
    def get_tags(self, obj):
        return ", ".join([tag.name for tag in obj.tags.all()])

# 3. Простая регистрация остальных моделей
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    pass

#admin.site.register(Tag)
#admin.site.register(Review)
admin.site.register(Sale)
admin.site.register(Banner)

from django.contrib import admin
from .models import Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at') # Колонки в списке
    list_filter = ('rating', 'product', 'created_at')         # Фильтры справа
    search_fields = ('text', 'user__username', 'product__title') # Поиск
