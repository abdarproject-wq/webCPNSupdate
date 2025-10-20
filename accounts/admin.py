# File: accounts/admin.py (GANTI DENGAN KODE INI)

from django.contrib import admin
from django.contrib.auth.models import Group

# Sembunyikan model Group yang tidak digunakan
admin.site.unregister(Group)