from django.db import models
# Предполагаем, что у вас есть приложение catalog с моделью Product
from catalog.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ('accepted', 'Accepted'),
        ('delivery', 'Delivery'),
        ('completed', 'Completed'),
    ]

    created_at = models.DateTimeField(auto_now_add=True)

    # Делаем эти поля необязательными, чтобы можно было создать "черновик" заказа
    full_name = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    delivery_type = models.CharField(max_length=50, blank=True, null=True)
    payment_type = models.CharField(max_length=50, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='accepted')

    # Связь с товарами через промежуточную таблицу
    products = models.ManyToManyField(Product, through='OrderProduct', related_name='orders')

    def __str__(self):
        return f"Order #{self.id} by {self.full_name or 'Anonymous'}"


class OrderProduct(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    count = models.PositiveIntegerField(default=1)

    def __str__(self):
        # Безопасный вывод, если у продукта еще нет тайтла в базе
        product_title = self.product.title if hasattr(self.product, 'title') else "Product"
        return f"{self.count} x {product_title} in Order #{self.order.id}"

