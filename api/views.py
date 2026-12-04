from decimal import Decimal, InvalidOperation

from django.db.models import Count
from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from catalog.models import Category, Product
from company_site.context_processors import COMPANY
from company_site.models import Complaint, Employee
from news.models import NewsArticle

from .serializers import (CategorySerializer, ComplaintSerializer, EmployeeSerializer, NewsSerializer,
                          ProductDetailSerializer, ProductSerializer)

TRUE_VALUES = ("1", "true", "yes", "так")


def _decimal_param(params, name):
    """Читає числовий параметр запиту; для некоректного значення повертає помилку 400."""
    raw = params.get(name)
    if not raw:
        return None
    try:
        value = Decimal(raw)
    except InvalidOperation:
        value = None
    if value is None or not value.is_finite():
        raise ValidationError({name: "Введіть число, наприклад 1500 або 99.90."})
    return value


class CompanyViewSet(viewsets.ViewSet):
    """Загальна інформація про компанію та кількість записів у довідниках."""

    def list(self, request):
        return Response({
            "name": COMPANY["name"],
            "tagline": COMPANY["tagline"],
            "founded": COMPANY["founded"],
            "contacts": {"email": COMPANY["email"], "phone": COMPANY["phone"]},
            "cities": COMPANY["cities"],
            "working_hours": COMPANY["hours"],
            "counts": {
                "categories": Category.objects.count(),
                "products": Product.objects.count(),
                "news": NewsArticle.objects.count(),
                "employees": Employee.objects.count(),
            },
        })


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Категорії товарів. Деталі — за slug; /categories/<slug>/products/ — товари категорії."""

    queryset = Category.objects.annotate(products_count=Count("products")).order_by("sort_order", "name")
    serializer_class = CategorySerializer
    lookup_field = "slug"

    @action(detail=True, methods=["get"])
    def products(self, request, slug=None):
        """Товари вибраної категорії (з пагінацією)."""
        category = self.get_object()
        queryset = Product.objects.select_related("category").filter(category=category).order_by("name", "pk")
        page = self.paginate_queryset(queryset)
        serializer = ProductSerializer(page, many=True, context=self.get_serializer_context())
        return self.get_paginated_response(serializer.data)


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог товарів.

    Параметри: ?category=gadgets  ?on_sale=true  ?min_price=500  ?max_price=3000
    ?search=ноутбук  ?ordering=-price  ?page=2  ?page_size=10
    """

    lookup_field = "slug"
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "slug", "category__name"]
    ordering_fields = ["name", "price", "discount"]
    ordering = ["category", "name", "pk"]

    def get_serializer_class(self):
        return ProductDetailSerializer if self.action == "retrieve" else ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.select_related("category")
        params = self.request.query_params
        if params.get("category"):
            queryset = queryset.filter(category__slug=params["category"])
        if params.get("on_sale", "").lower() in TRUE_VALUES:
            queryset = queryset.filter(discount__gt=0)
        minimum, maximum = _decimal_param(params, "min_price"), _decimal_param(params, "max_price")
        if minimum is not None:
            queryset = queryset.filter(price__gte=minimum)
        if maximum is not None:
            queryset = queryset.filter(price__lte=maximum)
        return queryset


class NewsViewSet(viewsets.ReadOnlyModelViewSet):
    """Новини компанії. Параметри: ?category=releases|events|company  ?featured=true"""

    queryset = NewsArticle.objects.order_by("-published_at", "-pk")
    serializer_class = NewsSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.get("category"):
            queryset = queryset.filter(category=params["category"])
        if params.get("featured", "").lower() in TRUE_VALUES:
            queryset = queryset.filter(is_featured=True)
        return queryset


class EmployeeViewSet(viewsets.ReadOnlyModelViewSet):
    """Керівництво компанії. Деталі — за slug."""

    queryset = Employee.objects.order_by("hired_year", "full_name")
    serializer_class = EmployeeSerializer
    lookup_field = "slug"


class ComplaintViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    """Подання скарги на товар або послугу (лише POST).

    Перегляд скарг через API закрито, бо вони містять персональні дані.
    Ліміт: 20 запитів на годину з однієї адреси.
    """

    queryset = Complaint.objects.all()
    serializer_class = ComplaintSerializer
    throttle_classes = [AnonRateThrottle]
