from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    # Укажите здесь реальные названия полей из вашей модели Order
    list_display = ('id', 'status', 'created_at')
