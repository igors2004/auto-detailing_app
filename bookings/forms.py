from django import forms
from django.utils import timezone

from core.forms import BootstrapFormMixin

from .models import Booking, Service


class SlotSearchForm(BootstrapFormMixin, forms.Form):
    service = forms.ModelChoiceField(
        queryset=Service.objects.filter(is_active=True),
        label="Usługa",
        empty_label="— wybierz usługę —",
    )
    day = forms.DateField(label="Dzień", widget=forms.DateInput(attrs={"type": "date"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["day"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_day(self):
        day = self.cleaned_data["day"]
        if day < timezone.localdate():
            raise forms.ValidationError("Wybierz dzisiejszą lub przyszłą datę.")
        return day


class BookingForm(BootstrapFormMixin, forms.ModelForm):
    slot = forms.ChoiceField(label="Godzina rozpoczęcia")

    class Meta:
        model = Booking
        fields = ("car", "phone", "notes")
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    field_order = ("slot", "car", "phone", "notes")

    def __init__(self, *args, slots=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slot"].choices = [
            (slot.isoformat(), timezone.localtime(slot).strftime("%H:%M"))
            for slot in slots
        ]
