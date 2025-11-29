from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("scan/<int:scan_id>/", views.scan_detail, name="scan_detail"),
    path("history/", views.history, name="history"),
]
