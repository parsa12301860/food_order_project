from django.urls import path
from . import views

urlpatterns = [
    path('<int:pk>/', views.restaurant_detail_view, name='restaurant_detail'),
    path('food/<int:food_id>/add/', views.add_to_cart_view, name='add_to_cart'),
    path('cart/<int:cart_id>/', views.cart_detail_view, name='cart_detail'),
    path('cart/<int:cart_id>/checkout/', views.checkout_view, name='checkout'),
    path('dashboard/', views.owner_dashboard_view, name='owner_dashboard'),
    path('dashboard/restaurant/create/', views.create_restaurant_view, name='create_restaurant'),
    path('dashboard/food/add/', views.add_food_view, name='add_food'),
    path('dashboard/food/<int:food_id>/edit/', views.edit_food_view, name='edit_food'),
    path('dashboard/food/<int:food_id>/delete/', views.delete_food_view, name='delete_food'),
]