"""Схема адрес REST API.

    /api/v1/                          корінь API зі списком ресурсів
    /api/v1/company/                  інформація про компанію
    /api/v1/categories/               категорії            /categories/<slug>/
    /api/v1/categories/<slug>/products/   товари категорії
    /api/v1/products/                 каталог товарів      /products/<slug>/
    /api/v1/news/                     новини               /news/<id>/
    /api/v1/employees/                керівництво          /employees/<slug>/
    /api/v1/complaints/               POST: подати скаргу

Правила іменування: версія в адресі (v1), іменники у множині, нижній регістр,
slug замість числових id там, де він є, фільтри — у параметрах запиту.
"""
from rest_framework.routers import APIRootView, DefaultRouter

from . import views

app_name = "api"


class ContosoApiRoot(APIRootView):
    """Публічне REST API компанії Contoso. Усі колекції підтримують пагінацію (?page=2), не більше 25 елементів на сторінці. Додайте ?format=json, щоб отримати чистий JSON."""

    name = "Contoso API v1"


class Router(DefaultRouter):
    APIRootView = ContosoApiRoot


router = Router()
router.register("company", views.CompanyViewSet, basename="company")
router.register("categories", views.CategoryViewSet, basename="category")
router.register("products", views.ProductViewSet, basename="product")
router.register("news", views.NewsViewSet, basename="news")
router.register("employees", views.EmployeeViewSet, basename="employee")
router.register("complaints", views.ComplaintViewSet, basename="complaint")

urlpatterns = router.urls
