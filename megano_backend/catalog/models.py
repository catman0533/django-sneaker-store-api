from django.contrib.auth.models import User
from django.db import models




class Category(models.Model):
    name = models.CharField(max_length=100, default='')
    slug = models.SlugField(unique=True, verbose_name='URL-метка', default='')
    icon = models.ImageField(upload_to='categories/icons/', null=True, blank=True, verbose_name='Иконка')
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories',
        verbose_name='Родительская категория'
    )

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='Тег')

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products', verbose_name='Категория')
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    count = models.IntegerField(default=0, verbose_name='Остаток')
    date = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    title = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Краткое описание')
    full_description = models.TextField(blank=True, verbose_name='Полное описание')
    free_delivery = models.BooleanField(default=False, verbose_name='Бесплатная доставка')
    tags = models.ManyToManyField(Tag, related_name='products', blank=True, verbose_name='Теги')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, verbose_name='Рейтинг')

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'

    def __str__(self):
        return self.title


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name='Товар')
    image = models.ImageField(upload_to='products/', verbose_name='Изображение')

    class Meta:
        verbose_name = 'Изображение товара'
        verbose_name_plural = 'Изображения товаров'

    def __str__(self):
        return f"Изображение для {self.product.title}"


# from django.db import models
# from django.contrib.auth.models import User
# from .models import Product  # Убедись, что Product импортируется правильно

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    text = models.TextField(verbose_name='Текст отзыва')
    rating = models.PositiveSmallIntegerField(verbose_name='Оценка')  # Число от 1 до 5
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f'{self.user.username} -> {self.product.title}'

    #
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Сначала сохраняем сам отзыв в базу

        # Находим все отзывы, которые привязаны к ЭТОМУ ЖЕ товару
        reviews = Review.objects.filter(product=self.product)

        # Считаем среднее арифметическое всех оценок товара
        total_rating = sum([r.rating for r in reviews]) / reviews.count()

        # Записываем посчитанный рейтинг в поле товара и сохраняем его
        self.product.rating = round(total_rating, 1)
        self.product.save()


class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales', verbose_name='Товар')
    sale_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена по акции')
    date_from = models.DateField(null=True, blank=True, verbose_name='Дата начала')
    date_to = models.DateField(null=True, blank=True, verbose_name='Дата окончания')

    class Meta:
        verbose_name = 'Скидка'
        verbose_name_plural = 'Скидки'

    def __str__(self):
        return f"Скидка на {self.product.title}&quot"


class Banner(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='banners', verbose_name='Товар')
    is_active = models.BooleanField(default=True, verbose_name='Активен')

    class Meta:
        verbose_name = 'Баннер'
        verbose_name_plural = 'Баннеры'

    def __str__(self):
        return f"Баннер: {self.product.title}"
