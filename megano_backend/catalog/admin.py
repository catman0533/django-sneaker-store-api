from django.contrib import admin
from .models import Product, Category, ProductImage, Sale, Banner, Review, Tag  # Добавили Tag в импорт


# 1. Инлайн для картинок товара (у вас уже был, оставляем)
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


# 2. ИНЛАЙН ДЛЯ ТЕГОВ (То, что требовал преподаватель!)
# Позволит выбирать и привязывать теги прямо внутри карточки товара
class TagInline(admin.TabularInline):
    model = Product.tags.through  # Связующая таблица ManyToMany
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    # Колонки в общем списке (убрали длинное описание description, чтобы таблица не разъезжалась)
    list_display = ('id', 'title', 'price', 'category', 'count', 'rating', 'get_tags')

    # Поля только для чтения (рейтинг рассчитывается автоматически, менять вручную нельзя)
    readonly_fields = ('rating',)

    # Основная сортировка по умолчанию (например, по ID или по названию)
    ordering = ('id',)

    # Поля, по которым работает поиск вверху страницы
    search_fields = ('title', 'description', 'category__name')

    # Фильтрация в правой колонке
    list_filter = ('category', 'price')

    # Подключаем оба инлайна: и картинки, и теги
    inlines = [ProductImageInline, TagInline]

    # Группировка всех полей карточки с помощью fieldsets
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'category', 'price', 'count', 'rating')
        }),
        ('Описания товара', {
            'classes': ('collapse',),  # Этот блок можно будет свернуть/развернуть
            'fields': ('description',),  # Если есть поле full_description — добавьте его сюда через запятую
        }),
    )

    # Оптимизация запросов к БД (у вас была, оставляем)
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('tags').select_related('category')

    # Отображение тегов в списке (у вас было, оставляем)
    @admin.display(description='Теги')
    def get_tags(self, obj):
        return ", ".join([tag.name for tag in obj.tags.all()])


# --- Регистрация остальных моделей ---

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'product', 'created_at')
    search_fields = ('text', 'user__username', 'product__title')


# Если вы хотите управлять тегами еще и отдельно (создавать новые, менять имена):
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ('name',)


admin.site.register(Sale)
admin.site.register(Banner)
