from django.conf import settings
from django.db import models

class Restaurant(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='restaurant', verbose_name='Owner')
    name = models.CharField(max_length=150, verbose_name='Restaurant Name')
    description = models.TextField(blank=True, verbose_name='Description')
    address = models.TextField(verbose_name='Address')
    phone = models.CharField(max_length=15, verbose_name='Phone')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Food(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='foods', verbose_name='Restaurant')
    name = models.CharField(max_length=150, verbose_name='Food Name')
    description = models.TextField(blank=True, verbose_name='Description')
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Price')
    is_available = models.BooleanField(default=True, verbose_name='Is Available')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} - {self.restaurant.name}'

class DiscountCode(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='discount_codes')
    code = models.CharField(max_length=50, verbose_name='Code')
    percentage = models.PositiveSmallIntegerField(verbose_name='Percentage')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')

    def __str__(self):
        return f'{self.code} ({self.percentage}%)'

class Cart(models.Model):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='carts', verbose_name='Customer')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Cart of {self.customer.username}'

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, verbose_name='Quantity')

    def __str__(self):
        return f'{self.food.name} x{self.quantity}'

class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PREPARING = 'preparing', 'Preparing'
        SENT = 'sent', 'Sent'
        DELIVERED = 'delivered', 'Delivered'

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders', verbose_name='Customer')
    restaurant = models.ForeignKey(Restaurant, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='Status')
    total_price = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='Total Price')
    address = models.TextField(verbose_name='Delivery Address')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Order #{self.pk}'

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey(Food, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(verbose_name='Quantity')
    unit_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Unit Price')

    def __str__(self):
        return f'{self.food.name} x{self.quantity}'