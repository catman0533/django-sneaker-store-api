import factory
from faker import Faker

from .models import Category, Product

# Инициализируем Faker для использования внутри функций (lazy_attribute)
fake = Faker(['ru_RU'])

# 1. Задаем список нужных категорий
CATEGORY_NAMES = ['Электроника', 'Телевизоры', 'Телефоны', 'Ноутбуки']


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Category
        # Если категория с таким title уже есть, фабрика вернет её, а не создаст новую
        django_get_or_create = ('title',)

    # Перебираем названия из списка по кругу
    title = factory.Iterator(CATEGORY_NAMES)
    image = factory.LazyAttribute(lambda _: {"src": "url", "alt": "img"})
    subcategories = factory.LazyAttribute(lambda _: [{"id": 1, "title": "Sub"}])


class ProductFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Product

    # category будет брать по очереди из CategoryFactory
    category = factory.SubFactory(CategoryFactory)
    price = factory.Faker('pydecimal', left_digits=4, right_digits=2, positive=True)
    count = factory.Faker('random_int', min=0, max=100)

    # Используем заранее созданный объект fake для генерации слова
    @factory.lazy_attribute
    def title(self):
        return f"{self.category.title} - Товар {fake.word()}"

    description = factory.Faker('text', max_nb_chars=100)
    fullDescription = factory.Faker('text', max_nb_chars=500)
    freeDelivery = factory.Faker('boolean')
    rating = factory.Faker('pyfloat', right_digits=1, min_value=1, max_value=5)
