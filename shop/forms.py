from django import forms

from core.forms import BootstrapFormMixin
from .models import Order


class AddToCartForm(BootstrapFormMixin, forms.Form):
    quantity = forms.IntegerField(
        label="Ilość",
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={"style": "max-width: 6rem"}),
    )


class OrderForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = (
            "first_name",
            "last_name",
            "email",
            "phone",
            "address",
            "postal_code",
            "city",
        )
