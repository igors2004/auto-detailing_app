from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower


class Category(models.Model):
    name = models.CharField('nazwa', max_length=100)

    class Meta:
        verbose_name = 'kategoria'
        verbose_name_plural = 'kategorie'
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                name='unique_category_name_case_insensitive',
                violation_error_message='Kategoria o tej nazwie już istnieje.',
            ),
        ]

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='kategoria',
    )
    name = models.CharField('nazwa', max_length=150)
    description = models.TextField('opis', blank=True)
    price = models.DecimalField(
        'cena (zł)',
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    stock = models.PositiveIntegerField('stan magazynowy', default=0)
    image = models.ImageField('zdjęcie', upload_to='products/', blank=True)
    is_active = models.BooleanField('aktywny', default=True)
    created_at = models.DateTimeField('utworzono', auto_now_add=True)
    updated_at = models.DateTimeField('zaktualizowano', auto_now=True)

    class Meta:
        verbose_name = 'produkt'
        verbose_name_plural = 'produkty'
        ordering = ['name']

    def __str__(self):
        return self.name