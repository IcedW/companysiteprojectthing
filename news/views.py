from django.shortcuts import render

from .data import CATEGORIES, NEWS


def index(request):
    return render(request, "news/index.html",
                  {"items": NEWS, "categories": CATEGORIES, "category": None})


def category(request, slug):
    """/news/releases, /news/events, /news/company"""
    found = next((c for c in CATEGORIES if c["slug"] == slug), None)
    if found is None:  # невідомий підрозділ → головна сторінка новин
        return index(request)
    items = [n for n in NEWS if n["category"] == slug]
    return render(request, "news/index.html",
                  {"items": items, "categories": CATEGORIES, "category": found})
