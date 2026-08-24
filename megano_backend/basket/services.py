from .models import Basket, BasketItem  # Добавили импорт Basket

class BasketService:
    @staticmethod
    def get_basket(user, session):
        """Всегда возвращает список словарей с одинаковой структурой"""
        if user.is_authenticated:
            # ИСПРАВЛЕНО: используем basket__user для фильтрации через связь
            items = BasketItem.objects.filter(basket__user=user)
            return list(items.values('product_id', 'quantity'))

        # Для гостя преобразуем словарь сессии в список
        basket_session = session.get('basket', {})
        return [
            {'product_id': p_id, 'quantity': qty}
            for p_id, qty in basket_session.items()
        ]

    @staticmethod
    def add_item(user, session, product_id, quantity):
        if user.is_authenticated:
            # ИСПРАВЛЕНО: Сначала находим или создаем корзину пользователя
            basket, _ = Basket.objects.get_or_create(user=user)

            # Теперь создаем или получаем товар именно в ЭТОЙ корзине
            item, created = BasketItem.objects.get_or_create(
                basket=basket,
                product_id=product_id,
                defaults={'quantity': quantity} # Если создаем новый, ставим qty
            )

            if not created:
                # Если товар уже был, просто прибавляем количество
                item.quantity += quantity
                item.save()

            return {"product_id": product_id, "quantity": item.quantity}
        else:
            # Логика для Сессии
            basket = session.get('basket', {})
            p_id = str(product_id)
            basket[p_id] = basket.get(p_id, 0) + quantity
            session['basket'] = basket
            return {"product_id": p_id, "quantity": basket[p_id]}

    @staticmethod
    def remove_item(user, session, product_id):
        if user.is_authenticated:
            # ИСПРАВЛЕНО: используем basket__user
            BasketItem.objects.filter(basket__user=user, product_id=product_id).delete()
        else:
            basket = session.get('basket', {})
            p_id = str(product_id)
            if p_id in basket:
                del basket[p_id]
                session['basket'] = basket
        return {"status": "deleted"}

def merge_guest_basket_to_user(user, session):
    """Переносит товары из сессии гостя в БД пользователя"""
    guest_basket = session.get('basket', {})
    if not guest_basket:
        return

    for p_id, qty in guest_basket.items():
        BasketService.add_item(
            user=user,
            session=session,
            product_id=int(p_id),
            quantity=int(qty)
        )

    del session['basket']
