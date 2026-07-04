

from django.db import models


class Category(models.Model):
    title = models.CharField(max_length=128)
    image = models.JSONField(default=dict)  # {"src": "...", "alt": "..."}
    subcategories = models.JSONField(default=list)  # [{"id": 1, "title": "..."}]


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    count = models.IntegerField(default=0)
    date = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255)
    description = models.TextField()
    fullDescription = models.TextField()
    freeDelivery = models.BooleanField(default=False)
    rating = models.FloatField(default=0.0)

    # Вложенные данные храним прямо в JSON
    images = models.JSONField(default=list)
    tags = models.JSONField(default=list)
    reviews = models.JSONField(default=list)
    specifications = models.JSONField(default=list)

    # Поле для эндпоинтов (popular, limited, sale, banner)
    label = models.CharField(max_length=20, blank=True, null=True)

