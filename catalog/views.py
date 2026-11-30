from django.shortcuts import render

from .data import CATEGORIES, PRODUCTS


def _catalog_context(products, active=None):
    """Збирає складний словник для сторінки каталогу.

    {
      "page":    {"title", "description", "active": Category | None},
      "filters": [Category, ...],
      "summary": {"count", "average", "on_sale", "cheapest": Product, "priciest": Product} | None,
      "groups":  [{"category": Category, "products": [Product, ...],
                   "discounted": [Product, ...], "subtotal": float}, ...],
    }
    """
    groups = []
    for category in CATEGORIES:
        items = [p for p in products if p.category == category.slug]
        if items:
            groups.append({
                "category": category,
                "products": items,
                "discounted": [p for p in items if p.discount > 0],
                "subtotal": round(sum(p.final_price for p in items), 2),
            })

    summary = None
    if products:
        summary = {
            "count": len(products),
            "average": round(sum(p.final_price for p in products) / len(products), 2),
            "on_sale": sum(1 for p in products if p.discount > 0),
            "cheapest": min(products, key=lambda p: p.final_price),
            "priciest": max(products, key=lambda p: p.final_price),
        }

    return {
        "page": {
            "title": active.name if active else "Усі товари",
            "description": active.description if active else "Гаджети, периферія та аксесуари від Contoso.",
            "active": active,
        },
        "filters": CATEGORIES,
        "summary": summary,
        "groups": groups,
    }


def index(request):
    return render(request, "catalog/index.html", _catalog_context(PRODUCTS))


def category(request, slug):
    """/catalog/gadgets, /catalog/peripherals, /catalog/accessories"""
    found = next((c for c in CATEGORIES if c.slug == slug), None)
    if found is None:  # невідомий підрозділ → головна сторінка каталогу
        return index(request)
    products = [p for p in PRODUCTS if p.category == slug]
    return render(request, "catalog/index.html", _catalog_context(products, found))


def product(request, slug):
    """/catalog/product/headphones"""
    found = next((p for p in PRODUCTS if p.slug == slug), None)
    if found is None:
        return index(request)
    context = {
        "product": found,
        "related": [p for p in PRODUCTS if p.category == found.category and p.slug != slug],
        # складний словник з ціновою інформацією
        "pricing": {
            "final": found.final_price,
            "old": found.price,
            "saving": found.saving,
            "has_discount": found.discount > 0,
            "badges": [label for label, on in (("Преміум", found.is_premium), ("Знижка", found.discount > 0)) if on],
        },
    }
    return render(request, "catalog/detail.html", context)
