from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from .forms import SignUpForm, LoginForm
from django.contrib import messages
def register_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created successfully! Please login.")
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'accounts/register.html', {'form': form})


from django.contrib import messages


def login_view(request):
    if request.method == 'POST':
        print("1. POST Request Received")
        form = LoginForm(request, data=request.POST)

        if form.is_valid():
            print("2. Form is Valid")
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user is not None:
                print("3. User Authenticated")
                login(request, user)
                print("4. Redirecting...")
                if user.role == 'restaurant':
                    return redirect('owner_dashboard')
                return redirect('home')
            else:
                print("3. Auth Failed")
                messages.error(request, "Invalid username or password. Please try again.")
        else:
            print("2. Form is INVALID. Errors:", form.errors)

    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('home')