from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models


class Service(models.Model):
    name = models.CharField('nazwa', max_length=100, unique=True)
    description = models.TextField('opis', blank=True)
    price = models.DecimalField(
        'cena (zł)',
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    duration_minutes = models.PositiveIntegerField(
        'czas trwania (min)',
        validators=[MinValueValidator(15)],
    )
    is_active = models.BooleanField('aktywna', default=True)
    created_at = models.DateTimeField('utworzono', auto_now_add=True)

    class Meta:
        verbose_name = 'usługa'
        verbose_name_plural = 'usługi'
        ordering = ['name']

    def __str__(self):
        return self.name