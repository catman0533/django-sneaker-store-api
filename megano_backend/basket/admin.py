from django.contrib import admin

from .models import BasketItem, Basket


@admin.register(Basket)
class BasketAdmin(admin.ModelAdmin):
    # 1. Ваш список полей + дата создания (помогает понять, насколько корзина свежая)
    list_display = ('id', 'user', 'session_key')

    # 2. Поиск: позволит искать корзину по email/имени пользователя или по session_key
    # Это критично, когда в базе будет > 100 корзин
    # search_fields = ('user__username', 'user__email', 'session_key')

    # 3. Фильтр: позволяет быстро отсеять корзины по дате
    # list_filter = ('created_at',)

    # 4. (Опционально) Если вы хотите видеть товары прямо в корзине
    # inlines = [BasketItemInline]


@admin.register(BasketItem)
class BasketItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'basket', 'product', 'quantity')
