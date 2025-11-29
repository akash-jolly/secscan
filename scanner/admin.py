from django.contrib import admin
from .models import Scan, Endpoint, FormEntry

admin.site.register(Scan)
admin.site.register(Endpoint)
admin.site.register(FormEntry)