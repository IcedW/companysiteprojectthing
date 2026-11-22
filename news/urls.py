from django.urls import path, re_path

from . import views

app_name = "news"

urlpatterns = [
    path("", views.index, name="index"),
    re_path(r"^(?P<slug>[-\w]+)/?$", views.category, name="category"),
    re_path(r"^.+$", views.index),  # catch-all
]
