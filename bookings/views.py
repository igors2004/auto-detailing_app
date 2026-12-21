from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingForm, SlotSearchForm
from .models import Booking, Service


def service_list(request):
    services = Service.objects.filter(is_active=True)
    return render(request, 'bookings/service_list.html', {'services': services})


@login_required
def booking_create(request):
    if 'day' in request.GET:
        search_form = SlotSearchForm(request.GET)
    else:
        search_form = SlotSearchForm(initial={'service': request.GET.get('service')})

    service = day = None
    slots = []
    booking_form = None

    if search_form.is_bound and search_form.is_valid():
        service = search_form.cleaned_data['service']
        day = search_form.cleaned_data['day']
        slots = service.get_available_slots(day)

        if request.method == 'POST':
            booking_form = BookingForm(request.POST, slots=slots)
            if booking_form.is_valid():
                booking = booking_form.save(commit=False)
                booking.user = request.user
                booking.service = service
                booking.start = datetime.fromisoformat(booking_form.cleaned_data['slot'])
                try:
                    booking.full_clean(exclude=['end', 'price'])
                except ValidationError as error:
                    booking_form.add_error('slot', error.messages)
                else:
                    booking.save()
                    messages.success(request, f'Zarezerwowano termin: {booking}.')
                    return redirect('my_bookings')
        else:
            booking_form = BookingForm(slots=slots)

    context = {
        'search_form': search_form,
        'booking_form': booking_form,
        'service': service,
        'day': day,
        'slots': slots,
    }
    return render(request, 'bookings/booking_form.html', context)

@login_required
def my_bookings(request):
    bookings = request.user.bookings.select_related('service')
    now = timezone.now()
    context = {
        'upcoming': bookings.filter(start__gte=now).order_by('start'),
        'past': bookings.filter(start__lt=now).order_by('-start'),
    }
    return render(request, 'bookings/my_bookings.html', context)


@login_required
@require_POST
def booking_cancel(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if booking.can_cancel():
        booking.status = Booking.Status.CANCELLED
        booking.save()
        messages.info(request, f'Anulowano rezerwację: {booking}.')
    else:
        messages.error(request, 'Tej rezerwacji nie można już anulować.')
    return redirect('my_bookings')