from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Booking, Service


def next_weekday(weekday):
    """Najbliższy przyszły dzień tygodnia (0 = poniedziałek, 6 = niedziela)."""
    today = timezone.localdate()
    days_ahead = (weekday - today.weekday()) % 7 or 7
    return today + timedelta(days=days_ahead)


def at(day, hour, minute=0):
    """Moment w czasie polskim, np. at(poniedziałek, 10, 30)."""
    return timezone.make_aware(datetime.combine(day, time(hour, minute)))


class BookingRulesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("jan", password="Haslo-testowe-123")
        cls.service = Service.objects.create(
            name="Mycie", price=Decimal("80.00"), duration_minutes=60
        )
        cls.monday = next_weekday(0)

    def make_booking(self, start, status=Booking.Status.PENDING):
        booking = Booking(
            user=self.user,
            service=self.service,
            start=start,
            car="Audi A4",
            phone="123456789",
            status=status,
        )
        booking.full_clean(exclude=["end", "price"])
        booking.save()
        return booking

    def test_end_and_price_are_calculated(self):
        booking = self.make_booking(at(self.monday, 10))
        self.assertEqual(booking.end, at(self.monday, 11))
        self.assertEqual(booking.price, Decimal("80.00"))

    def test_overlapping_booking_is_rejected(self):
        self.make_booking(at(self.monday, 10))
        with self.assertRaises(ValidationError):
            self.make_booking(at(self.monday, 10, 30))

    def test_back_to_back_bookings_are_allowed(self):
        self.make_booking(at(self.monday, 10))
        self.make_booking(at(self.monday, 9))
        self.make_booking(at(self.monday, 11))

    def test_cancelled_booking_frees_the_slot(self):
        self.make_booking(at(self.monday, 10), status=Booking.Status.CANCELLED)
        self.make_booking(at(self.monday, 10))

    def test_sunday_is_closed(self):
        with self.assertRaises(ValidationError):
            self.make_booking(at(next_weekday(6), 10))

    def test_booking_must_end_before_closing(self):
        with self.assertRaises(ValidationError):
            self.make_booking(at(self.monday, 17, 30))

    def test_booking_in_the_past_is_rejected(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        with self.assertRaises(ValidationError):
            self.make_booking(at(yesterday, 10))

    def test_available_slots_skip_taken_times(self):
        self.make_booking(at(self.monday, 10))
        slots = [
            timezone.localtime(s).time()
            for s in self.service.get_available_slots(self.monday)
        ]
        self.assertIn(time(8, 0), slots)
        self.assertNotIn(time(9, 30), slots)
        self.assertNotIn(time(10, 0), slots)
        self.assertNotIn(time(10, 30), slots)
        self.assertIn(time(11, 0), slots)
        self.assertEqual(slots[-1], time(17, 0))

    def test_cancel_deadline_24_hours(self):
        soon = Booking(
            user=self.user,
            service=self.service,
            start=timezone.now() + timedelta(hours=5),
        )
        later = Booking(
            user=self.user,
            service=self.service,
            start=timezone.now() + timedelta(days=3),
        )
        self.assertFalse(soon.can_cancel())
        self.assertTrue(later.can_cancel())


class BookingViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.jan = User.objects.create_user("jan", password="Haslo-testowe-123")
        cls.anna = User.objects.create_user("anna", password="Haslo-testowe-123")
        service = Service.objects.create(
            name="Mycie", price=Decimal("80.00"), duration_minutes=60
        )
        cls.booking = Booking.objects.create(
            user=cls.jan,
            service=service,
            start=at(next_weekday(0), 10),
            car="Audi A4",
            phone="123456789",
        )

    def test_booking_page_requires_login(self):
        response = self.client.get(reverse("booking_create"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('booking_create')}"
        )

    def test_user_cannot_cancel_someone_elses_booking(self):
        self.client.force_login(self.anna)
        response = self.client.post(reverse("booking_cancel", args=[self.booking.pk]))
        self.assertEqual(response.status_code, 404)
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.Status.PENDING)

    def test_cancel_requires_post(self):
        self.client.force_login(self.jan)
        response = self.client.get(reverse("booking_cancel", args=[self.booking.pk]))
        self.assertEqual(response.status_code, 405)

    def test_calendar_is_only_for_staff(self):
        self.client.force_login(self.jan)
        response = self.client.get(reverse("booking_calendar"))
        self.assertEqual(response.status_code, 302)
