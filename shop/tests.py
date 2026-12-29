from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product

ORDER_DATA = {
    "first_name": "Jan",
    "last_name": "Kowalski",
    "email": "jan@example.com",
    "phone": "123456789",
    "address": "ul. Testowa 1",
    "postal_code": "00-001",
    "city": "Warszawa",
}


class ShopTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("jan", password="Haslo-testowe-123")
        category = Category.objects.create(name="Szampony")
        # Nazwy dobrane tak, by produkt A był przetwarzany przed B (sortowanie po nazwie)
        cls.product_a = Product.objects.create(
            category=category, name="A szampon", price=Decimal("50.00"), stock=5
        )
        cls.product_b = Product.objects.create(
            category=category, name="B wosk", price=Decimal("30.00"), stock=1
        )

    def add_to_cart(self, product, quantity):
        return self.client.post(
            reverse("cart_add", args=[product.pk]), {"quantity": quantity}
        )


class CartTests(ShopTestCase):
    def test_add_to_cart(self):
        self.add_to_cart(self.product_a, 2)
        self.assertEqual(self.client.session["cart"], {str(self.product_a.pk): 2})

    def test_cannot_add_more_than_stock(self):
        self.add_to_cart(self.product_a, 6)
        self.assertNotIn(str(self.product_a.pk), self.client.session.get("cart", {}))


class OrderTests(ShopTestCase):
    def test_checkout_requires_login(self):
        response = self.client.get(reverse("checkout"))
        self.assertEqual(response.status_code, 302)

    def test_order_decreases_stock_and_copies_price(self):
        self.client.force_login(self.user)
        self.add_to_cart(self.product_a, 2)
        response = self.client.post(reverse("checkout"), ORDER_DATA)

        order = Order.objects.get()
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))
        self.product_a.refresh_from_db()
        self.assertEqual(self.product_a.stock, 3)
        self.assertEqual(order.items.get().price, Decimal("50.00"))
        self.assertEqual(order.total(), Decimal("100.00"))
        self.assertEqual(self.client.session["cart"], {})

    def test_price_change_does_not_affect_existing_order(self):
        self.client.force_login(self.user)
        self.add_to_cart(self.product_a, 1)
        self.client.post(reverse("checkout"), ORDER_DATA)
        Product.objects.filter(pk=self.product_a.pk).update(price=Decimal("99.00"))
        self.assertEqual(Order.objects.get().total(), Decimal("50.00"))

    def test_order_is_rolled_back_when_stock_runs_out(self):
        self.client.force_login(self.user)
        self.add_to_cart(self.product_a, 2)
        self.add_to_cart(self.product_b, 1)
        Product.objects.filter(pk=self.product_b.pk).update(stock=0)

        self.client.post(reverse("checkout"), ORDER_DATA)

        self.assertEqual(Order.objects.count(), 0)
        self.product_a.refresh_from_db()
        self.assertEqual(self.product_a.stock, 5)

    def test_user_cannot_see_someone_elses_order(self):
        order = Order.objects.create(user=self.user, **ORDER_DATA)
        anna = User.objects.create_user("anna", password="Haslo-testowe-123")
        self.client.force_login(anna)
        response = self.client.get(reverse("order_detail", args=[order.pk]))
        self.assertEqual(response.status_code, 404)
