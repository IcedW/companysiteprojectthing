from django.shortcuts import render

from .data import CATEGORIES, PRODUCTS


def index(request):
    return render(request, "catalog/index.html",
                  {"products": PRODUCTS, "categories": CATEGORIES, "category": None})


def category(request, slug):
    """/catalog/gadgets, /catalog/peripherals, /catalog/accessories"""
    found = next((c for c in CATEGORIES if c["slug"] == slug), None)
    if found is None:  # невідомий підрозділ → головна сторінка каталогу
        return index(request)
    products = [p for p in PRODUCTS if p.category == slug]
    return render(request, "catalog/index.html",
                  {"products": products, "categories": CATEGORIES, "category": found})


def product(request, slug):
    """/catalog/product/headphones"""
    found = next((p for p in PRODUCTS if p.slug == slug), None)
    if found is None:
        return index(request)
    related = [p for p in PRODUCTS if p.category == found.category and p.slug != slug]
    return render(request, "catalog/detail.html", {"product": found, "related": related})
