from django import forms
from .models import Order, Food, Restaurant

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ('address', 'phone')

class FoodForm(forms.ModelForm):
    class Meta:
        model = Food
        fields = ('name', 'description', 'price', 'is_available')

class RestaurantForm(forms.ModelForm):
    class Meta:
        model = Restaurant
        fields = ('name', 'description', 'address', 'phone')

        class OrderForm(forms.ModelForm):
            class Meta:
                model = Order
                fields = ('address', 'phone')

            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                for field in self.fields.values():
                    field.widget.attrs.update({'class': 'form-control'})