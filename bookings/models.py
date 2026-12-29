from datetime import datetime, timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone

from .schedule import CANCEL_DEADLINE_HOURS, SLOT_MINUTES, get_opening_hours


class Service(models.Model):
    name = models.CharField("nazwa", max_length=100)
    description = models.TextField("opis", blank=True)
    price = models.DecimalField(
        "cena (zł)",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    duration_minutes = models.PositiveIntegerField(
        "czas trwania (min)",
        validators=[MinValueValidator(15)],
    )
    is_active = models.BooleanField("aktywna", default=True)
    created_at = models.DateTimeField("utworzono", auto_now_add=True)

    class Meta:
        verbose_name = "usługa"
        verbose_name_plural = "usługi"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_service_name_case_insensitive",
                violation_error_message="Usługa o tej nazwie już istnieje (wielkość liter nie ma znaczenia).",
            ),
        ]

    def __str__(self):
        return self.name

    def get_available_slots(self, day):
        """Lista godzin rozpoczęcia, w których ta usługa zmieści się danego dnia."""
        hours = get_opening_hours(day)
        if hours is None:
            return []

        opening, closing = hours
        duration = timedelta(minutes=self.duration_minutes)
        current = timezone.make_aware(datetime.combine(day, opening))
        closing_time = timezone.make_aware(datetime.combine(day, closing))
        now = timezone.now()

        busy = list(
            Booking.objects.filter(start__lt=closing_time, end__gt=current)
            .exclude(status=Booking.Status.CANCELLED)
            .values_list("start", "end")
        )

        slots = []
        while current + duration <= closing_time:
            slot_end = current + duration
            is_free = all(
                slot_end <= busy_start or current >= busy_end
                for busy_start, busy_end in busy
            )
            if current > now and is_free:
                slots.append(current)
            current += timedelta(minutes=SLOT_MINUTES)
        return slots


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "oczekująca"
        CONFIRMED = "confirmed", "potwierdzona"
        COMPLETED = "completed", "zrealizowana"
        CANCELLED = "cancelled", "anulowana"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="klient",
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT,
        related_name="bookings",
        verbose_name="usługa",
    )
    start = models.DateTimeField("początek")
    end = models.DateTimeField("koniec", editable=False)
    price = models.DecimalField(
        "cena (zł)", max_digits=8, decimal_places=2, editable=False
    )
    car = models.CharField("samochód (marka i model)", max_length=100)
    phone = models.CharField(
        "telefon",
        max_length=20,
        validators=[
            RegexValidator(r"^\+?[0-9 ]{9,15}$", "Podaj poprawny numer telefonu.")
        ],
    )
    notes = models.TextField("uwagi", blank=True)
    status = models.CharField(
        "status",
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField("utworzono", auto_now_add=True)

    class Meta:
        verbose_name = "rezerwacja"
        verbose_name_plural = "rezerwacje"
        ordering = ["start"]

    def __str__(self):
        local_start = timezone.localtime(self.start)
        return f"{self.service} – {local_start:%d.%m.%Y %H:%M}"

    @classmethod
    def overlapping(cls, start, end, exclude_pk=None):
        """Rezerwacje (poza anulowanymi), które nakładają się na przedział start–end."""
        bookings = cls.objects.filter(start__lt=end, end__gt=start).exclude(
            status=cls.Status.CANCELLED
        )
        if exclude_pk:
            bookings = bookings.exclude(pk=exclude_pk)
        return bookings

    def clean(self):
        super().clean()
        if (
            not self.start
            or not self.service_id
            or self.status == self.Status.CANCELLED
        ):
            return

        start = timezone.localtime(self.start)
        end = start + timedelta(minutes=self.service.duration_minutes)

        start_changed = (
            self._state.adding
            or not Booking.objects.filter(pk=self.pk, start=self.start).exists()
        )
        if start_changed and start < timezone.now():
            raise ValidationError(
                {"start": "Nie można zarezerwować terminu w przeszłości."}
            )

        hours = get_opening_hours(start.date())
        if hours is None:
            raise ValidationError({"start": "W tym dniu studio jest nieczynne."})

        opening, closing = hours
        if start.time() < opening or end.time() > closing or end.date() != start.date():
            raise ValidationError(
                {
                    "start": f"Wizyta musi mieścić się w godzinach otwarcia "
                    f"({opening:%H:%M}–{closing:%H:%M})."
                }
            )

        if Booking.overlapping(start, end, exclude_pk=self.pk).exists():
            raise ValidationError({"start": "Ten termin koliduje z inną rezerwacją."})

    def can_cancel(self):
        """Czy klient może jeszcze sam anulować tę rezerwację."""
        deadline = self.start - timedelta(hours=CANCEL_DEADLINE_HOURS)
        return (
            self.status in (self.Status.PENDING, self.Status.CONFIRMED)
            and timezone.now() < deadline
        )

    def save(self, *args, **kwargs):
        self.end = self.start + timedelta(minutes=self.service.duration_minutes)
        if self.price is None:
            self.price = self.service.price
        super().save(*args, **kwargs)
