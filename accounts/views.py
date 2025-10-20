# File: accounts/views.py (GANTI DENGAN KODE INI)

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import AuthenticationForm
from .forms import CustomUserCreationForm

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('core:dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('core:dashboard')
    else:
        form = AuthenticationForm()
        
    return render(request, 'accounts/login.html', {'form': form})

# === PERUBAHAN UTAMA ADA DI FUNGSI INI ===
@require_POST # 1. Hanya mengizinkan metode POST untuk keamanan
@login_required # 2. Memastikan hanya pengguna yang sudah login yang bisa mengakses
def logout_view(request):
    logout(request)
    # Arahkan ke homepage setelah logout
    return redirect('landingpage:index')