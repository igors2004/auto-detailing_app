from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

class Service(models.Model):
    name = models.CharField('nazwa', max_length=100)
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
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                name='unique_service_name_case_insensitive',
                violation_error_message='Usługa o tej nazwie już istnieje (wielkość liter nie ma znaczenia).',
            ),
        ]

    def __str__(self):
        return self.name

class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'oczekująca'
        CONFIRMED = 'confirmed', 'potwierdzona'
        COMPLETED = 'completed', 'zrealizowana'
        CANCELLED = 'cancelled', 'anulowana'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='bookings',
        verbose_name='klient',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name='bookings',
        verbose_name='usługa',
    )
    start = models.DateTimeField('początek')
    end = models.DateTimeField('koniec', editable=False)
    price = models.DecimalField('cena (zł)', max_digits=8, decimal_places=2, editable=False)
    car = models.CharField('samochód (marka i model)', max_length=100)
    phone = models.CharField(
        'telefon',
        max_length=20,
        validators=[RegexValidator(r'^\+?[0-9 ]{9,15}$', 'Podaj poprawny numer telefonu.')],
    )
    notes = models.TextField('uwagi', blank=True)
    status = models.CharField(
        'status',
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField('utworzono', auto_now_add=True)

    class Meta:
        verbose_name = 'rezerwacja'
        verbose_name_plural = 'rezerwacje'
        ordering = ['start']

    def __str__(self):
        local_start = timezone.localtime(self.start)
        return f'{self.service} – {local_start:%d.%m.%Y %H:%M}'

    def save(self, *args, **kwargs):
        self.end = self.start + timedelta(minutes=self.service.duration_minutes)
        if self.price is None:
            self.price = self.service.price
        super().save(*args, **kwargs)