"""Опис сутностей, якими керує панель: модель, форма, колонки таблиці."""
from dataclasses import dataclass
from typing import Callable

from django.db.models import Count
from django.utils import timezone
from django.utils.text import Truncator

from catalog.models import Category, Product
from company_site.models import Complaint, Employee
from company_site.templatetags.site_filters import money
from news.models import NewsArticle

from . import forms


@dataclass
class Entity:
    slug: str            # частина адреси: /panel/<slug>/
    title: str           # назва вкладки та сторінки
    new_label: str       # заголовок форми створення
    model: type
    form: type
    columns: list        # [(заголовок, функція(obj) -> значення), ...]
    queryset: Callable   # функція без аргументів: оптимізований QuerySet
    empty_text: str = "Записів ще немає"

    @property
    def headers(self):
        return [header for header, _ in self.columns]


ENTITIES = {e.slug: e for e in [
    Entity(
        "categories", "Категорії", "Нова категорія", Category, forms.CategoryForm,
        [("Назва", lambda o: o.name), ("Slug", lambda o: o.slug),
         ("Порядок", lambda o: o.sort_order), ("Товарів", lambda o: o.product_count)],
        lambda: Category.objects.annotate(product_count=Count("products")),
        "Категорій ще немає. Створіть першу форму зліва.",
    ),
    Entity(
        "products", "Товари", "Новий товар", Product, forms.ProductForm,
        [("Назва", lambda o: o.name), ("Категорія", lambda o: o.category.name),
         ("Ціна", lambda o: money(o.price)), ("Знижка", lambda o: f"{o.discount}%"),
         ("До сплати", lambda o: money(o.final_price))],
        lambda: Product.objects.select_related("category"),
        "Товарів ще немає. Спершу додайте категорію.",
    ),
    Entity(
        "news", "Новини", "Нова новина", NewsArticle, forms.NewsForm,
        [("Заголовок", lambda o: o.title), ("Категорія", lambda o: o.get_category_display()),
         ("Дата", lambda o: o.published_at.strftime("%d.%m.%Y")),
         ("На головній", lambda o: "так" if o.is_featured else "ні")],
        lambda: NewsArticle.objects.all(),
        "Новин ще немає.",
    ),
    Entity(
        "employees", "Співробітники", "Новий співробітник", Employee, forms.EmployeeForm,
        [("Ім’я", lambda o: o.full_name), ("Посада", lambda o: o.position),
         ("З року", lambda o: o.hired_year), ("Стаж", lambda o: f"{o.tenure} р.")],
        lambda: Employee.objects.all(),
        "Співробітників ще немає.",
    ),
    Entity(
        "complaints", "Скарги", "Нова скарга", Complaint, forms.ComplaintForm,
        [("Створено", lambda o: timezone.localtime(o.created_at).strftime("%d.%m.%Y %H:%M")),
         ("Автор", lambda o: o.full_name), ("Email", lambda o: o.email),
         ("Предмет", lambda o: o.product.name if o.product else "послуга"),
         ("Опис", lambda o: Truncator(o.description).chars(60))],
        lambda: Complaint.objects.select_related("product"),
        "Скарг поки немає.",
    ),
]}
