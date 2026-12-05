from django.contrib import admin
from django.urls import path, include
from restaurants import views as restaurant_views
from accounts import views as account_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', account_views.login_view, name='login'),
    path('home/', restaurant_views.home_view, name='home'),
    path('accounts/', include('accounts.urls')),
    path('restaurants/', include('restaurants.urls')),
]