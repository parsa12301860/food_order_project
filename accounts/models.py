from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = 'customer', 'Customer'
        RESTAURANT = 'restaurant', 'Restaurant Owner'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER, verbose_name='Role')
    phone = models.CharField(max_length=11, blank=True, verbose_name='Phone Number')
    address = models.TextField(blank=True, verbose_name='Address')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.username} ({self.get_role_display()})'