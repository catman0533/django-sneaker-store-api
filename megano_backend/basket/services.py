from .models import Basket, BasketItem

class BasketService:

    @staticmethod
    def get_basket(user, session):
        if user.is_authenticated:
            return BasketItem.objects.filter(basket__user=user)

        basket_session = session.get('basket', {})
        items = []

        for p_id, qty in basket_session.items():
            # Импорт можно вынести в начало файла
            from catalog.models import Product

            try:
                product = Product.objects.get(id=int(p_id))
                # Создаем объект BasketItem в памяти, БЕЗ сохранения в базу
                item = BasketItem(product=product, quantity=int(qty))
                items.append(item)
            except Product.DoesNotExist:
                continue

        return items

    @staticmethod
    def add_item(user, session, product_id, quantity):
        product_id = int(product_id)
        quantity = int(quantity)

        if user.is_authenticated:
            basket, _ = Basket.objects.get_or_create(user=user)
            item, created = BasketItem.objects.get_or_create(
                basket=basket,
                product_id=product_id,
                defaults={'quantity': quantity}
            )

            if not created:
                item.quantity += quantity
                item.save()

            return {"product_id": product_id, "quantity": item.quantity}
        else:
            basket = session.get('basket', {})
            p_id = str(product_id)
            basket[p_id] = basket.get(p_id, 0) + quantity
            session['basket'] = basket
            session.modified = True
            return {"product_id": p_id, "quantity": basket[p_id]}

    @staticmethod
    def remove_item(user, session, product_id, count=None):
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
                        item.save()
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

    if 'basket' in session:
        del session['basket']
        session.modified = True
