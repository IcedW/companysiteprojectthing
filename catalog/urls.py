from django.urls import path, re_path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.index, name="index"),
    re_path(r"^product/(?P<slug>[-\w]+)/?$", views.product, name="product"),
    re_path(r"^(?P<slug>[-\w]+)/?$", views.category, name="category"),
    # catch-all: будь-який інший хвіст шляху → головна сторінка каталогу
    re_path(r"^.+$", views.index),
]
