from django.contrib import messages
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Restaurant, Food, Cart, CartItem, Order, OrderItem
from .forms import OrderForm, RestaurantForm, FoodForm


def home_view(request):
    if request.user.is_authenticated and request.user.role == 'restaurant':
        restaurants = Restaurant.objects.filter(owner=request.user, is_active=True)
    else:
        restaurants = Restaurant.objects.filter(is_active=True)

    return render(request, 'restaurants/home.html', {'restaurants': restaurants})

def restaurant_detail_view(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    foods = restaurant.foods.filter(is_available=True)
    return render(request, 'restaurants/restaurant_detail.html', {'restaurant': restaurant, 'foods': foods})


@login_required
def add_to_cart_view(request, food_id):
    if request.user.role != 'customer':
        messages.error(request, "Restaurant owners cannot place orders.")
        return redirect('owner_dashboard')
    food = get_object_or_404(Food, id=food_id)
    cart, created = Cart.objects.get_or_create(customer=request.user, restaurant=food.restaurant)
    item, created = CartItem.objects.get_or_create(cart=cart, food=food)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('cart_detail', cart_id=cart.id)


@login_required
def cart_detail_view(request, cart_id):
    if request.user.role != 'customer':
        return redirect('owner_dashboard')
    cart = get_object_or_404(Cart, id=cart_id, customer=request.user)
    return render(request, 'restaurants/cart_detail.html', {'cart': cart})


@login_required
def checkout_view(request, cart_id):
    if request.user.role != 'customer':
        return redirect('owner_dashboard')
    cart = get_object_or_404(Cart, id=cart_id, customer=request.user)
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user
            order.restaurant = cart.restaurant
            order.total_price = cart.total_price
            order.save()

            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    food=item.food,
                    food_name=item.food.name,
                    quantity=item.quantity,
                    unit_price=item.food.price
                )
            cart.delete()
            return redirect('home')
    else:
        form = OrderForm()
    return render(request, 'restaurants/checkout.html', {'form': form, 'cart': cart})

@login_required
def owner_dashboard_view(request):
    if request.user.role != 'restaurant':
        messages.error(request, "You are not authorized to view this page.")
        return redirect('home')

    restaurant = Restaurant.objects.filter(owner=request.user).first()
    foods = []
    if restaurant:
        foods = restaurant.foods.all()

    return render(request, 'restaurants/owner_dashboard.html', {
        'restaurant': restaurant,
        'foods': foods
    })


@login_required
def create_restaurant_view(request):
    if request.user.role != 'restaurant':
        messages.error(request, "You are not authorized to view this page.")
        return redirect('home')

    if Restaurant.objects.filter(owner=request.user).exists():
        messages.warning(request, "You already have a restaurant.")
        return redirect('owner_dashboard')

    if request.method == 'POST':
        form = RestaurantForm(request.POST)
        if form.is_valid():
            restaurant = form.save(commit=False)
            restaurant.owner = request.user
            restaurant.save()
            messages.success(request, "Restaurant created successfully!")
            return redirect('owner_dashboard')
    else:
        form = RestaurantForm()

    return render(request, 'restaurants/create_restaurant.html', {'form': form})


@login_required
def add_food_view(request):
    if request.user.role != 'restaurant':
        messages.error(request, "You are not authorized to view this page.")
        return redirect('home')

    restaurant = Restaurant.objects.filter(owner=request.user).first()
    if not restaurant:
        messages.warning(request, "Please create a restaurant first.")
        return redirect('create_restaurant')

    if request.method == 'POST':
        form = FoodForm(request.POST)
        if form.is_valid():
            food = form.save(commit=False)
            food.restaurant = restaurant
            food.save()
            messages.success(request, "Food added successfully!")
            return redirect('owner_dashboard')
    else:
        form = FoodForm()

    return render(request, 'restaurants/food_form.html', {'form': form, 'title': 'Add New Food'})


@login_required
def edit_food_view(request, food_id):
    if request.user.role != 'restaurant':
        return redirect('home')

    food = get_object_or_404(Food, id=food_id, restaurant__owner=request.user)

    if request.method == 'POST':
        form = FoodForm(request.POST, instance=food)
        if form.is_valid():
            form.save()
            messages.success(request, "Food updated successfully!")
            return redirect('owner_dashboard')
    else:
        form = FoodForm(instance=food)

    return render(request, 'restaurants/food_form.html', {'form': form, 'title': 'Edit Food'})


@login_required
def delete_food_view(request, food_id):
    if request.user.role != 'restaurant':
        return redirect('home')

    food = get_object_or_404(Food, id=food_id, restaurant__owner=request.user)

    if request.method == 'POST':
        food.delete()
        messages.success(request, "Food deleted successfully.")
        return redirect('owner_dashboard')

    return render(request, 'restaurants/confirm_delete_food.html', {'food': food})