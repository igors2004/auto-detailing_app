from django.db import transaction

from .models import OrderItem, Product


class OutOfStockError(Exception):
    """Zgłaszany, gdy w magazynie brakuje produktu z koszyka."""


@transaction.atomic
def place_order(user, form, cart):
    """Tworzy zamówienie z koszyka i zmniejsza stany magazynowe (wszystko albo nic)."""
    order = form.save(commit=False)
    order.user = user
    order.save()

    for item in cart:
        product = Product.objects.select_for_update().get(pk=item["product"].pk)
        if item["quantity"] > product.stock:
            raise OutOfStockError(
                f"Produkt „{product.name}” jest dostępny tylko w liczbie {product.stock} szt. "
                f"Zmień ilość w koszyku."
            )
        OrderItem.objects.create(
            order=order,
            product=product,
            price=product.price,
            quantity=item["quantity"],
        )
        product.stock -= item["quantity"]
        product.save(update_fields=["stock"])

    return order
