from decimal import Decimal

from django.db import models
from django.db.models.functions import Lower
from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator


class Category(models.Model):
    name = models.CharField("nazwa", max_length=100)

    class Meta:
        verbose_name = "kategoria"
        verbose_name_plural = "kategorie"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_category_name_case_insensitive",
                violation_error_message="Kategoria o tej nazwie już istnieje.",
            ),
        ]

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="kategoria",
    )
    name = models.CharField("nazwa", max_length=150)
    description = models.TextField("opis", blank=True)
    price = models.DecimalField(
        "cena (zł)",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock = models.PositiveIntegerField("stan magazynowy", default=0)
    image = models.ImageField("zdjęcie", upload_to="products/", blank=True)
    is_active = models.BooleanField("aktywny", default=True)
    created_at = models.DateTimeField("utworzono", auto_now_add=True)
    updated_at = models.DateTimeField("zaktualizowano", auto_now=True)

    class Meta:
        verbose_name = "produkt"
        verbose_name_plural = "produkty"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Order(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "nowe"
        PAID = "paid", "opłacone"
        SHIPPED = "shipped", "wysłane"
        CANCELLED = "cancelled", "anulowane"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="klient",
    )
    first_name = models.CharField("imię", max_length=50)
    last_name = models.CharField("nazwisko", max_length=50)
    email = models.EmailField("e-mail")
    phone = models.CharField(
        "telefon",
        max_length=20,
        validators=[
            RegexValidator(r"^\+?[0-9 ]{9,15}$", "Podaj poprawny numer telefonu.")
        ],
    )
    address = models.CharField("ulica i numer", max_length=150)
    postal_code = models.CharField(
        "kod pocztowy",
        max_length=6,
        validators=[RegexValidator(r"^\d{2}-\d{3}$", "Podaj kod w formacie 00-000.")],
    )
    city = models.CharField("miejscowość", max_length=100)
    status = models.CharField(
        "status", max_length=20, choices=Status.choices, default=Status.NEW
    )
    created_at = models.DateTimeField("złożono", auto_now_add=True)

    class Meta:
        verbose_name = "zamówienie"
        verbose_name_plural = "zamówienia"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Zamówienie nr {self.pk}"

    def total(self):
        return sum((item.total for item in self.items.all()), Decimal("0.00"))


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="zamówienie",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="produkt",
    )
    price = models.DecimalField("cena (zł)", max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField("ilość", validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "pozycja zamówienia"
        verbose_name_plural = "pozycje zamówienia"

    def __str__(self):
        return f"{self.product} × {self.quantity}"

    @property
    def total(self):
        return self.price * self.quantity
