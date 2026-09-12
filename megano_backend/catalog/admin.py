from django.contrib import admin
from .models import Product, Category, ProductImage, Tag, Review, Sale, Banner  # Импортируем всё сразу

# 1. Настройка Inline (чтобы картинки редактировались прямо в карточке товара)
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1

# 2. Настройка админки для Product (Рекомендуемый способ)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Колонки в списке товаров
    # ВАЖНО: Убедитесь, что в модели Product есть метод count, иначе будет ошибка!
    # Если 'count' — это не метод, просто удалите его из списка ниже.
    list_display = ('id', 'title', 'price')

    # Подключаем картинки внутрь товара
    inlines = [ProductImageInline]

# 3. Простая регистрация остальных моделей
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    pass

admin.site.register(Tag)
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
