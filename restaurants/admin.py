from django.contrib import admin
from .models import Restaurant, Food, Order, OrderItem, Cart, CartItem, DiscountCode


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'phone', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'owner__username', 'phone')


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    list_display = ('name', 'restaurant', 'price', 'is_available')
    list_filter = ('is_available', 'restaurant')
    search_fields = ('name',)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'restaurant', 'status', 'total_price', 'created_at')
    list_filter = ('status', 'restaurant')
    search_fields = ('customer__username',)


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ('code', 'restaurant', 'percentage', 'used_count', 'max_uses', 'is_active')
    list_filter = ('is_active', 'restaurant')


admin.site.register(OrderItem)
admin.site.register(Cart)
admin.site.register(CartItem)