from django.shortcuts import render

NAV = [
    {"key": "home", "url": "home", "label": "Головна"},
    {"key": "news", "url": "news", "label": "Новини"},
    {"key": "management", "url": "management", "label": "Керівництво"},
    {"key": "about", "url": "about", "label": "Про компанію"},
    {"key": "contacts", "url": "contacts", "label": "Контакти"},
]


def _page(request, key, template, status=200):
    return render(request, template, {"nav": NAV, "section": key}, status=status)


def home(request):
    return _page(request, "home", "home.html")


# `extra` — «сміттєвий» залишок шляху (/news/yellowsubmarine → "yellowsubmarine").
# Він ігнорується: у будь-якому випадку показується головна сторінка розділу.
def news(request, extra=None):
    return _page(request, "news", "news.html")


def management(request, extra=None):
    return _page(request, "management", "management.html")


def about(request, extra=None):
    return _page(request, "about", "about.html")


def contacts(request, extra=None):
    return _page(request, "contacts", "contacts.html")


def not_found(request, exception=None):
    return _page(request, "404", "404.html", status=404)
