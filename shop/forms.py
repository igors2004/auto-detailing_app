from django import forms

from core.forms import BootstrapFormMixin


class AddToCartForm(BootstrapFormMixin, forms.Form):
    quantity = forms.IntegerField(
        label='Ilość',
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={'style': 'max-width: 6rem'}),
    )