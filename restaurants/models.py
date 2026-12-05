from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Restaurant(models.Model):
    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='restaurant', verbose_name='Owner',
        limit_choices_to={'role': 'restaurant'},
    )
    name = models.CharField(max_length=150, verbose_name='Restaurant Name')
    description = models.TextField(blank=True, verbose_name='Description')
    address = models.TextField(verbose_name='Address')
    phone = models.CharField(max_length=15, verbose_name='Phone')
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Food(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='foods', verbose_name='Restaurant')
    name = models.CharField(max_length=150, verbose_name='Food Name')
    description = models.TextField(blank=True, verbose_name='Description')
    price = models.DecimalField(
        max_digits=10, decimal_places=0, verbose_name='Price',
        validators=[MinValueValidator(0)],
    )
    is_available = models.BooleanField(default=True, verbose_name='Is Available')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ('restaurant', 'name')

    def __str__(self):
        return f'{self.name} - {self.restaurant.name}'


class DiscountCode(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='discount_codes')
    code = models.CharField(max_length=50, verbose_name='Code')
    percentage = models.PositiveSmallIntegerField(
        verbose_name='Percentage',
        validators=[MinValueValidator(1), MaxValueValidator(100)],
    )
    is_active = models.BooleanField(default=True, verbose_name='Is Active')
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True)
    max_uses = models.PositiveIntegerField(default=100)
    used_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('restaurant', 'code')

    @property
    def is_valid(self):
        now = timezone.now()
        if not self.is_active or self.used_count >= self.max_uses:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        return self.valid_from <= now

    def __str__(self):
        return f'{self.code} ({self.percentage}%)'


class Cart(models.Model):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='carts', verbose_name='Customer',
        limit_choices_to={'role': 'customer'},
    )
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('customer', 'restaurant')

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    def __str__(self):
        return f'Cart of {self.customer.username}'


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey(Food, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(
        default=1, verbose_name='Quantity',
        validators=[MinValueValidator(1)],
    )

    class Meta:
        unique_together = ('cart', 'food')

    @property
    def subtotal(self):
        return self.food.price * self.quantity

    def __str__(self):
        return f'{self.food.name} x{self.quantity}'


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        PREPARING = 'preparing', 'Preparing'
        SENT = 'sent', 'Sent'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='orders', verbose_name='Customer',
        limit_choices_to={'role': 'customer'},
    )
    restaurant = models.ForeignKey(Restaurant, on_delete=models.PROTECT, related_name='orders')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, verbose_name='Status')
    total_price = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name='Total Price')
    address = models.TextField(verbose_name='Delivery Address')
    phone = models.CharField(max_length=15, blank=True, verbose_name='Phone')
    discount_code = models.ForeignKey(
        DiscountCode, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='orders',
    )
    discount_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order #{self.pk}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    food = models.ForeignKey(Food, on_delete=models.PROTECT)
    food_name = models.CharField(max_length=150, blank=True)
    quantity = models.PositiveIntegerField(
        verbose_name='Quantity',
        validators=[MinValueValidator(1)],
    )
    unit_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name='Unit Price')

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f'{self.food.name} x{self.quantity}'