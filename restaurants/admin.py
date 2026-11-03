from django.contrib import admin
from .models import Restaurant, Food, Order, OrderItem, Cart, CartItem, DiscountCode

admin.site.register(Restaurant)
admin.site.register(Food)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(DiscountCode)
