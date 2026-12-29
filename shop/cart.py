from decimal import Decimal

from .models import Product

CART_SESSION_KEY = "cart"


class Cart:
    """Koszyk zapisany w sesji: {id_produktu: ilość}."""

    def __init__(self, request):
        self.session = request.session
        self.items = self.session.setdefault(CART_SESSION_KEY, {})

    def add(self, product, quantity=1):
        """Dodaje produkt. Zwraca False, gdy w magazynie jest za mało sztuk."""
        key = str(product.pk)
        new_quantity = self.items.get(key, 0) + quantity
        if new_quantity > product.stock:
            return False
        self.items[key] = new_quantity
        self.save()
        return True

    def update(self, product, quantity):
        """Ustawia ilość produktu. Zwraca False, gdy w magazynie jest za mało sztuk."""
        if quantity > product.stock:
            return False
        self.items[str(product.pk)] = quantity
        self.save()
        return True

    def remove(self, product):
        self.items.pop(str(product.pk), None)
        self.save()

    def clear(self):
        self.items.clear()
        self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        products = Product.objects.filter(pk__in=self.items.keys(), is_active=True)
        for product in products:
            quantity = self.items[str(product.pk)]
            yield {
                "product": product,
                "quantity": quantity,
                "total": product.price * quantity,
            }

    def __len__(self):
        return sum(self.items.values())

    def total(self):
        return sum((item["total"] for item in self), Decimal("0.00"))
