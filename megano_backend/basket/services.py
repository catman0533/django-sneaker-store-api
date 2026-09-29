from .models import Basket, BasketItem
from catalog.models import Product


class BasketService:
    #Сервис управления корзиной. Поддерживает два хранилища: БД (для авторизованных)
    #и сессию (для гостей

    @staticmethod
    def get_basket(user, session):
        #Возвращает список товаров в корзин
        if user.is_authenticated:
            return BasketItem.objects.filter(
                basket__user=user
            ).select_related(
                'product'
            ).prefetch_related(
                'product__images'
            )
        # Обработка гостевой корзины из сесси
        basket_session = session.get('basket', {})
        items = []

        if not basket_session:
            return items

        # Получаем все продукты из БД одним запросом по списку ID из сесси
        product_ids = [int(p_id) for p_id in basket_session.keys()]
        
        
        
        products = Product.objects.filter(
            id__in=product_ids
        ).select_related(
            'category'
        ).prefetch_related(
            'images'
        )

        # Делаем словарь {id: объект_продукта} для быстрого поиска в цикл
        products_dict = {p.id: p for p in products}

        # Превращаем данные из сессии в "виртуальные" объекты BasketItem.
        # Это нужно, чтобы шаблоны/API работали с гостями так же, как с авторизованными
        for p_id, qty in basket_session.items():
            product = products_dict.get(int(p_id))
            if product:
                item = BasketItem(product=product, quantity=int(qty))
                items.append(item)

        return items

    @staticmethod
    def add_item(user, session, product_id, quantity):
        #Добавляет товар в корзину или увеличивает его количество, если он уже там есть
        product_id = int(product_id)
        quantity = int(quantity)

        if user.is_authenticated:
            # get_or_create вернет корзину, либо создаст новую, если её нет
            basket, _ = Basket.objects.get_or_create(user=user)
            item, created = BasketItem.objects.get_or_create(
                basket=basket,
                product_id=product_id,
                defaults={'quantity': quantity}
            )

            if not created:
                item.quantity += quantity
                item.save(update_fields=['quantity'])

            return {"product_id": product_id, "quantity": item.quantity}
        else:
            # Работа с сессией: ключи в JSON словарях всегда строки (str
            basket = session.get('basket', {})
            p_id = str(product_id)
            basket[p_id] = basket.get(p_id, 0) + quantity
            # Сохраняем обновленный словарь и ставим флаг modified, чтобы Django обновил сессии
            session['basket'] = basket
            session.modified = True
            return {"product_id": p_id, "quantity": basket[p_id]}

    @staticmethod
    def remove_item(user, session, product_id, count=None):
        #Удаляет товар целиком или уменьшает его количество (если передан параметр count)
        product_id = int(product_id)
        if count is not None:
            count = int(count)

        if user.is_authenticated:
            item = BasketItem.objects.filter(basket__user=user, product_id=product_id).first()
            if item:
                if count:
                    item.quantity -= count
                    if item.quantity <= 0:
                        item.delete()
                    else:
                        item.save(update_fields=['quantity'])
                else:
                    item.delete()
        else:
            basket = session.get('basket', {})
            p_id = str(product_id)
            if p_id in basket:
                if count:
                    basket[p_id] -= count
                    if basket[p_id] <= 0:
                        del basket[p_id]
                else:
                    del basket[p_id]
                session['basket'] = basket
                session.modified = True

        return {"status": "success"}


# Функция вынесена ИЗ класса, чтобы импорты работали корректно
def merge_guest_basket_to_user(user, session):
    #Переносит товары из сессии в БД. Вызывается при логине/ренистрации
    guest_basket = session.get('basket', {})
    if not guest_basket:
        return
    # Проходим по корзине гостя и добавляем всё в профиль пользователя через метод сервиса
    for p_id, qty in guest_basket.items():
        BasketService.add_item(
            user=user,
            session=session,
            product_id=int(p_id),
            quantity=int(qty)
        )
    # После слияния очищаем корзину из сессии
    if 'basket' in session:
        del session['basket']
        session.modified = True
