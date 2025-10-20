# File: landingpage/views.py (GANTI DENGAN KODE INI)

from django.shortcuts import render, redirect
from django.urls import reverse
from .models import Package, Testimonial, FAQ

def landing_page_view(request):
    """
    Menampilkan landing page jika user belum login,
    dan mengalihkan ke dashboard jika sudah login.
    """
    if request.user.is_authenticated:
        return redirect(reverse('core:dashboard'))
    
    # Ambil data dari database untuk ditampilkan di template
    packages = Package.objects.all().order_by('price')
    testimonials = Testimonial.objects.all()
    faqs = FAQ.objects.all().order_by('order')

    context = {
        'packages': packages,
        'testimonials': testimonials,
        'faqs': faqs,
    }
    
    return render(request, 'landingpage/index.html', context)