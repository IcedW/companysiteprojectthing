from decimal import Decimal

from django.core.paginator import Paginator
from django.db.models import Avg, DecimalField, ExpressionWrapper, F
from django.shortcuts import render

from .models import Category, Product

PAGE_SIZE = 25  # не більше 25 товарів на сторінці

# Ціна з урахуванням знижки, обчислена на рівні бази даних
NET_PRICE = ExpressionWrapper(
    F("price") * (100 - F("discount")) / 100,
    output_field=DecimalField(max_digits=12, decimal_places=2),
)


def _products():
    # стабільне сортування (з pk), щоб товари не «стрибали» між сторінками
    return Product.objects.select_related("category").order_by("category", "name", "pk")


def _summary(products):
    """Підсумок по всьому вибору (не лише по поточній сторінці)."""
    count = products.count()
    if not count:
        return None
    priced = products.annotate(net=NET_PRICE)
    average = priced.aggregate(avg=Avg("net"))["avg"]
    return {
        "count": count,
        "average": round(Decimal(str(average)), 2),
        "on_sale": products.filter(discount__gt=0).count(),
        "cheapest": priced.order_by("net", "name").first(),
        "priciest": priced.order_by("-net", "name").first(),
    }


def _groups(products):
    """Групує товари поточної сторінки за категоріями."""
    groups, by_category = [], {}
    for product in products:
        group = by_category.get(product.category_id)
        if group is None:
            group = by_category[product.category_id] = {
                "category": product.category, "products": [], "discounted": [], "subtotal": Decimal("0"),
            }
            groups.append(group)
        group["products"].append(product)
        group["subtotal"] += product.final_price
        if product.discount > 0:
            group["discounted"].append(product)
    return groups


def _context(request, products, active=None):
    """Складний словник для шаблону каталогу (пагінація + групи + підсумок)."""
    paginator = Paginator(products, PAGE_SIZE)
    page_obj = paginator.get_page(request.GET.get("page"))  # некоректний номер → найближча сторінка
    page_range = [
        {"number": n} if isinstance(n, int) else {"gap": True}
        for n in paginator.get_elided_page_range(page_obj.number, on_each_side=2, on_ends=1)
    ]
    return {
        "page": {
            "title": active.name if active else "Усі товари",
            "description": active.description if active else "Гаджети, периферія та аксесуари від Contoso.",
            "active": active,
        },
        "filters": Category.objects.all(),
        "summary": _summary(products),
        "groups": _groups(page_obj.object_list),
        "page_obj": page_obj,
        "paginator": paginator,
        "page_range": page_range,
    }


def index(request):
    return render(request, "catalog/index.html", _context(request, _products()))


def category(request, slug):
    """/catalog/gadgets, /catalog/peripherals, /catalog/accessories"""
    found = Category.objects.filter(slug=slug).first()
    if found is None:  # невідомий підрозділ → головна сторінка каталогу
        return index(request)
    return render(request, "catalog/index.html", _context(request, _products().filter(category=found), found))


def product(request, slug):
    """/catalog/product/headphones"""
    found = _products().filter(slug=slug).first()
    if found is None:
        return index(request)
    context = {
        "product": found,
        "related": list(_products().filter(category=found.category).exclude(pk=found.pk)[:4]),
        "pricing": {
            "final": found.final_price,
            "old": found.price,
            "saving": found.saving,
            "has_discount": found.discount > 0,
            "badges": [label for label, on in (("Преміум", found.is_premium), ("Знижка", found.discount > 0)) if on],
        },
    }
    return render(request, "catalog/detail.html", context)
