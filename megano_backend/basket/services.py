from .models import Basket, BasketItem  # Импортируйте ваши модели

def merge_guest_basket_to_user(user, session_key):
    """
    Функция переносит товары из корзины гостя (по session_key)
    в корзину пользователя (по user_id).
    """
    # 1. Находим корзину гостя
    guest_basket = Basket.objects.filter(session_key=session_key).first()

    if not guest_basket:
        return  # Если гостевой корзины нет, делать нечего

    # 2. Находим или создаем корзину пользователя
    user_basket, _ = Basket.objects.get_or_create(user=user)

    # 3. Переносим товары
    # Берем все товары из гостевой корзины
    guest_items = guest_basket.items.all()

    for item in guest_items:
        # Проверяем, есть ли уже такой товар в корзине пользователя
        user_item, created = BasketItem.objects.get_or_create(
            basket=user_basket,
            product=item.product  # Предположим, поле называется product
        )

        if not created:
            # Если товар уже был, просто прибавляем количество
            user_item.quantity += item.quantity
            user_item.save()
        else:
            # Если товара не было, копируем его количество
            user_item.quantity = item.quantity
            user_item.save()

    # 4. Очищаем гостевую корзину (удаляем её полностью)
    guest_basket.delete()